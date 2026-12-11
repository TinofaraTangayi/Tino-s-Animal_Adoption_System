import re
from .exceptions import ValidationError, PermissionDenied, NotFoundError


def require_role(user, allowed_roles):
    if not user:
        raise PermissionDenied("Please log in before performing this action.")
    if user.get("role") not in allowed_roles:
        raise PermissionDenied("You do not have permission to perform this action.")


def require_text(value, field_name, max_length=500):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} is required.")
    value = value.strip()
    if len(value) > max_length:
        raise ValidationError(f"{field_name} must be {max_length} characters or fewer.")
    return value


def validate_email(email):
    email = require_text(email, "Email", 254).lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValidationError("Enter a valid email address.")
    return email


def validate_phone(phone):
    phone = require_text(phone, "Phone number", 30)
    if len(phone) < 5:
        raise ValidationError("Enter a valid phone number.")
    return phone


def fetch_one(connection, query, params=()):
    row = connection.execute(query, params).fetchone()
    if row is None:
        raise NotFoundError("The requested record was not found.")
    return dict(row)


def rows_to_dicts(rows):
    return [dict(row) for row in rows]
