from .database import database_connection
from .helpers import require_role, require_text, rows_to_dicts, fetch_one
from .exceptions import ValidationError, NotFoundError
from datetime import date


class MedicalService:
    def add_record(self, current_user, animal_id, record_type, description,
                   record_date, next_due_date=None, veterinarian=""):
        require_role(current_user, {"admin", "staff"})
        record_type = require_text(record_type, "Record type", 60)
        description = require_text(description, "Description", 1000)
        veterinarian = (veterinarian or "").strip()
        try:
            date.fromisoformat(record_date)
            if next_due_date:
                date.fromisoformat(next_due_date)
        except (TypeError, ValueError):
            raise ValidationError("Dates must use YYYY-MM-DD format.")

        with database_connection() as connection:
            fetch_one(connection, "SELECT animal_id FROM animals WHERE animal_id=?",
                      (int(animal_id),))
            cursor = connection.execute(
                """INSERT INTO medical_records
                   (animal_id, record_type, description, record_date, next_due_date, veterinarian)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (int(animal_id), record_type, description, record_date,
                 next_due_date or None, veterinarian)
            )
            return cursor.lastrowid

    def list_records(self, current_user, animal_id):
        require_role(current_user, {"admin", "staff"})
        with database_connection() as connection:
            rows = connection.execute(
                """SELECT * FROM medical_records WHERE animal_id=?
                   ORDER BY record_date DESC""",
                (int(animal_id),)
            ).fetchall()
            return rows_to_dicts(rows)

    def delete_record(self, current_user, record_id):
        require_role(current_user, {"admin", "staff"})
        with database_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM medical_records WHERE record_id=?",
                (int(record_id),)
            )
            if cursor.rowcount == 0:
                raise NotFoundError("Medical record not found.")
