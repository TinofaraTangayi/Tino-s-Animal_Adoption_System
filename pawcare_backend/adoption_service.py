from .database import database_connection
from .helpers import require_role, require_text, rows_to_dicts, fetch_one
from .exceptions import ValidationError, ConflictError, NotFoundError, PermissionDenied


class AdoptionService:
    def submit_application(self, current_user, animal_id, reason, applicant_id=None):
        require_role(current_user, {"admin", "staff", "applicant"})
        reason = require_text(reason, "Reason for adoption", 2000)

        if current_user["role"] == "applicant":
            applicant_id = current_user.get("applicant_id")
        elif applicant_id is None:
            raise ValidationError("Select an applicant for this application.")

        if not applicant_id:
            raise ValidationError("Applicant information is required.")

        with database_connection() as connection:
            animal = fetch_one(
                connection, "SELECT status FROM animals WHERE animal_id=?",
                (int(animal_id),)
            )
            if animal["status"] != "Available":
                raise ConflictError("This animal is not currently available.")
            fetch_one(connection, "SELECT applicant_id FROM applicants WHERE applicant_id=?",
                      (int(applicant_id),))
            cursor = connection.execute(
                """INSERT INTO applications(animal_id, applicant_id, reason)
                   VALUES (?, ?, ?)""",
                (int(animal_id), int(applicant_id), reason)
            )
            return cursor.lastrowid

    def list_applications(self, current_user, status=None):
        require_role(current_user, {"admin", "staff", "applicant"})
        if status and status not in {"Pending", "Approved", "Rejected", "Withdrawn"}:
            raise ValidationError("Invalid application status.")
        clauses, params = [], []
        if current_user["role"] == "applicant":
            clauses.append("ap.applicant_id = ?")
            params.append(current_user["applicant_id"])
        if status:
            clauses.append("ap.status = ?")
            params.append(status)
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        query = """
            SELECT ap.*, an.name AS animal_name, an.species,
                   p.full_name AS applicant_name, p.email AS applicant_email,
                   u.username AS reviewer_username
            FROM applications ap
            JOIN animals an ON an.animal_id = ap.animal_id
            JOIN applicants p ON p.applicant_id = ap.applicant_id
            LEFT JOIN users u ON u.user_id = ap.reviewed_by
        """
        with database_connection() as connection:
            return rows_to_dicts(connection.execute(
                query + where + " ORDER BY ap.submitted_at DESC", params
            ).fetchall())

    def review_application(self, current_user, application_id, decision, notes=""):
        require_role(current_user, {"admin", "staff"})
        if decision not in {"Approved", "Rejected"}:
            raise ValidationError("Decision must be Approved or Rejected.")
        notes = (notes or "").strip()

        with database_connection() as connection:
            application = fetch_one(
                connection,
                """SELECT application_id, animal_id, applicant_id, status
                   FROM applications WHERE application_id=?""",
                (int(application_id),)
            )
            if application["status"] != "Pending":
                raise ConflictError("Only pending applications can be reviewed.")

            animal = fetch_one(
                connection, "SELECT status FROM animals WHERE animal_id=?",
                (application["animal_id"],)
            )

            if decision == "Approved":
                if animal["status"] != "Available":
                    raise ConflictError("This animal is no longer available.")
                existing = connection.execute(
                    "SELECT 1 FROM adoptions WHERE animal_id=?",
                    (application["animal_id"],)
                ).fetchone()
                if existing:
                    raise ConflictError("An adoption record already exists for this animal.")

                connection.execute(
                    """UPDATE applications
                       SET status='Approved', reviewed_at=CURRENT_TIMESTAMP,
                           reviewed_by=?, review_notes=?
                       WHERE application_id=?""",
                    (current_user["user_id"], notes, int(application_id))
                )
                connection.execute(
                    """INSERT INTO adoptions(application_id, animal_id, applicant_id, notes)
                       VALUES (?, ?, ?, ?)""",
                    (int(application_id), application["animal_id"],
                     application["applicant_id"], notes)
                )
                connection.execute(
                    "UPDATE animals SET status='Adopted' WHERE animal_id=?",
                    (application["animal_id"],)
                )
                # Other pending applications for the same animal are rejected.
                connection.execute(
                    """UPDATE applications
                       SET status='Rejected', reviewed_at=CURRENT_TIMESTAMP,
                           reviewed_by=?, review_notes='Animal has been adopted.'
                       WHERE animal_id=? AND application_id<>? AND status='Pending'""",
                    (current_user["user_id"], application["animal_id"], int(application_id))
                )
            else:
                connection.execute(
                    """UPDATE applications
                       SET status='Rejected', reviewed_at=CURRENT_TIMESTAMP,
                           reviewed_by=?, review_notes=?
                       WHERE application_id=?""",
                    (current_user["user_id"], notes, int(application_id))
                )

    def withdraw_application(self, current_user, application_id):
        require_role(current_user, {"applicant"})
        with database_connection() as connection:
            application = fetch_one(
                connection,
                "SELECT applicant_id, status FROM applications WHERE application_id=?",
                (int(application_id),)
            )
            if application["applicant_id"] != current_user["applicant_id"]:
                raise PermissionDenied("You can only withdraw your own application.")
            if application["status"] != "Pending":
                raise ConflictError("Only pending applications can be withdrawn.")
            connection.execute(
                "UPDATE applications SET status='Withdrawn' WHERE application_id=?",
                (int(application_id),)
            )

    def list_adoptions(self, current_user):
        require_role(current_user, {"admin", "staff"})
        with database_connection() as connection:
            rows = connection.execute(
                """SELECT ad.*, an.name AS animal_name, an.species,
                          p.full_name AS applicant_name, p.phone, p.email
                   FROM adoptions ad
                   JOIN animals an ON an.animal_id = ad.animal_id
                   JOIN applicants p ON p.applicant_id = ad.applicant_id
                   ORDER BY ad.adoption_date DESC"""
            ).fetchall()
            return rows_to_dicts(rows)
