from .database import database_connection
from .helpers import require_role, require_text, validate_email, validate_phone, rows_to_dicts, fetch_one
from .exceptions import ValidationError, ConflictError, NotFoundError


class ApplicantService:
    def list_applicants(self, current_user, search=""):
        require_role(current_user, {"admin", "staff"})
        search = (search or "").strip()
        pattern = f"%{search}%"
        with database_connection() as connection:
            rows = connection.execute(
                """SELECT applicant_id, full_name, phone, email, address, created_at
                   FROM applicants
                   WHERE full_name LIKE ? OR email LIKE ? OR phone LIKE ?
                   ORDER BY full_name""",
                (pattern, pattern, pattern)
            ).fetchall()
            return rows_to_dicts(rows)

    def get_applicant(self, current_user, applicant_id):
        if current_user and current_user.get("role") == "applicant":
            if current_user.get("applicant_id") != int(applicant_id):
                from .exceptions import PermissionDenied
                raise PermissionDenied("You can only view your own applicant profile.")
        else:
            require_role(current_user, {"admin", "staff"})
        with database_connection() as connection:
            return fetch_one(
                connection,
                """SELECT applicant_id, full_name, phone, email, address, created_at
                   FROM applicants WHERE applicant_id = ?""",
                (int(applicant_id),)
            )

    def update_applicant(self, current_user, applicant_id, full_name, phone, email, address):
        applicant_id = int(applicant_id)
        if current_user and current_user.get("role") == "applicant":
            if current_user.get("applicant_id") != applicant_id:
                from .exceptions import PermissionDenied
                raise PermissionDenied("You can only update your own profile.")
        else:
            require_role(current_user, {"admin", "staff"})

        values = (
            require_text(full_name, "Full name", 120),
            validate_phone(phone),
            validate_email(email),
            require_text(address, "Address", 300)
        )
        try:
            with database_connection() as connection:
                cursor = connection.execute(
                    """UPDATE applicants
                       SET full_name = ?, phone = ?, email = ?, address = ?
                       WHERE applicant_id = ?""",
                    (*values, applicant_id)
                )
                if cursor.rowcount == 0:
                    raise NotFoundError("Applicant not found.")
        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                raise ConflictError("That email address is already registered.") from error
            raise
