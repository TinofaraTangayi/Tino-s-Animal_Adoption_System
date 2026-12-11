from .database import database_connection
from .security import hash_password, verify_password
from .helpers import require_role, require_text, validate_email, validate_phone, fetch_one
from .exceptions import ValidationError, AuthenticationError, ConflictError, NotFoundError


class AuthService:
    def register_applicant(self, username, password, full_name, phone, email, address):
        """Create an applicant profile and its login account."""
        username = require_text(username, "Username", 40)
        if len(username) < 3:
            raise ValidationError("Username must contain at least 3 characters.")
        if not isinstance(password, str) or len(password) < 8:
            raise ValidationError("Password must contain at least 8 characters.")

        full_name = require_text(full_name, "Full name", 120)
        phone = validate_phone(phone)
        email = validate_email(email)
        address = require_text(address, "Address", 300)
        password_hash, salt = hash_password(password)

        try:
            with database_connection() as connection:
                cursor = connection.execute(
                    """INSERT INTO applicants(full_name, phone, email, address)
                       VALUES (?, ?, ?, ?)""",
                    (full_name, phone, email, address)
                )
                applicant_id = cursor.lastrowid
                cursor = connection.execute(
                    """INSERT INTO users(username, password_hash, password_salt,
                                          role, applicant_id)
                       VALUES (?, ?, ?, 'applicant', ?)""",
                    (username, password_hash, salt, applicant_id)
                )
                return cursor.lastrowid
        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                raise ConflictError("That username or email address is already registered.") from error
            raise

    def create_staff_account(self, current_user, username, password, role="staff"):
        require_role(current_user, {"admin"})
        username = require_text(username, "Username", 40)
        if len(username) < 3:
            raise ValidationError("Username must contain at least 3 characters.")
        if not isinstance(password, str) or len(password) < 8:
            raise ValidationError("Password must contain at least 8 characters.")
        if role not in {"admin", "staff"}:
            raise ValidationError("Staff accounts must have the admin or staff role.")

        password_hash, salt = hash_password(password)
        try:
            with database_connection() as connection:
                cursor = connection.execute(
                    """INSERT INTO users(username, password_hash, password_salt, role)
                       VALUES (?, ?, ?, ?)""",
                    (username, password_hash, salt, role)
                )
                return cursor.lastrowid
        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                raise ConflictError("That username is already in use.") from error
            raise

    def login(self, username, password):
        username = require_text(username, "Username", 40)
        if not isinstance(password, str) or not password:
            raise AuthenticationError("Invalid username or password.")

        with database_connection() as connection:
            row = connection.execute(
                """SELECT user_id, username, password_hash, password_salt,
                          role, applicant_id, is_active
                   FROM users WHERE username = ? COLLATE NOCASE""",
                (username,)
            ).fetchone()

        if row is None or not row["is_active"]:
            raise AuthenticationError("Invalid username or password.")
        if not verify_password(password, row["password_hash"], row["password_salt"]):
            raise AuthenticationError("Invalid username or password.")

        return {
            "user_id": row["user_id"],
            "username": row["username"],
            "role": row["role"],
            "applicant_id": row["applicant_id"]
        }

    def change_password(self, current_user, old_password, new_password):
        if not current_user:
            raise AuthenticationError("Please log in first.")
        if not isinstance(new_password, str) or len(new_password) < 8:
            raise ValidationError("New password must contain at least 8 characters.")

        with database_connection() as connection:
            row = connection.execute(
                "SELECT password_hash, password_salt FROM users WHERE user_id = ?",
                (current_user["user_id"],)
            ).fetchone()
            if row is None:
                raise NotFoundError("User account not found.")
            if not verify_password(old_password, row["password_hash"], row["password_salt"]):
                raise AuthenticationError("Current password is incorrect.")

            new_hash, new_salt = hash_password(new_password)
            connection.execute(
                "UPDATE users SET password_hash = ?, password_salt = ? WHERE user_id = ?",
                (new_hash, new_salt, current_user["user_id"])
            )

    def list_users(self, current_user):
        require_role(current_user, {"admin"})
        with database_connection() as connection:
            rows = connection.execute(
                """SELECT user_id, username, role, applicant_id, is_active, created_at
                   FROM users ORDER BY user_id DESC"""
            ).fetchall()
            return [dict(row) for row in rows]

    def set_user_active(self, current_user, user_id, is_active):
        require_role(current_user, {"admin"})
        if current_user["user_id"] == int(user_id) and not is_active:
            raise ValidationError("You cannot deactivate your own account.")
        with database_connection() as connection:
            cursor = connection.execute(
                "UPDATE users SET is_active = ? WHERE user_id = ?",
                (1 if is_active else 0, int(user_id))
            )
            if cursor.rowcount == 0:
                raise NotFoundError("User account not found.")
