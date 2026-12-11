from .database import database_connection
from .helpers import require_role, require_text, rows_to_dicts, fetch_one
from .exceptions import ValidationError, ConflictError, NotFoundError
from .image_service import save_animal_image, delete_stored_image


class AnimalService:
    def add_animal(self, current_user, name, species, breed="", age_years=0,
                   gender="Unknown", description="", image_source=None):
        require_role(current_user, {"admin", "staff"})
        name = require_text(name, "Animal name", 80)
        species = require_text(species, "Species", 50)
        breed = (breed or "").strip()
        description = (description or "").strip()
        try:
            age_years = float(age_years)
        except (TypeError, ValueError):
            raise ValidationError("Age must be a number.")
        if age_years < 0 or age_years > 100:
            raise ValidationError("Age must be between 0 and 100 years.")
        if gender not in {"Male", "Female", "Unknown"}:
            raise ValidationError("Gender must be Male, Female or Unknown.")

        image_path = save_animal_image(image_source) if image_source else None
        try:
            with database_connection() as connection:
                cursor = connection.execute(
                    """INSERT INTO animals
                       (name, species, breed, age_years, gender, description, image_path)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (name, species, breed, age_years, gender, description, image_path)
                )
                return cursor.lastrowid
        except Exception:
            if image_path:
                delete_stored_image(image_path)
            raise

    def update_animal(self, current_user, animal_id, name, species, breed="",
                      age_years=0, gender="Unknown", description="",
                      status="Available", image_source=None):
        require_role(current_user, {"admin", "staff"})
        animal_id = int(animal_id)
        name = require_text(name, "Animal name", 80)
        species = require_text(species, "Species", 50)
        breed = (breed or "").strip()
        description = (description or "").strip()
        try:
            age_years = float(age_years)
        except (TypeError, ValueError):
            raise ValidationError("Age must be a number.")
        if age_years < 0 or age_years > 100:
            raise ValidationError("Age must be between 0 and 100 years.")
        if gender not in {"Male", "Female", "Unknown"}:
            raise ValidationError("Invalid gender.")
        if status not in {"Available", "Adopted", "Unavailable"}:
            raise ValidationError("Invalid animal status.")

        new_image_path = save_animal_image(image_source) if image_source else None
        old_image_path = None
        try:
            with database_connection() as connection:
                existing = fetch_one(
                    connection, "SELECT image_path FROM animals WHERE animal_id = ?",
                    (animal_id,)
                )
                old_image_path = existing["image_path"]
                if status != "Adopted":
                    has_adoption = connection.execute(
                        "SELECT 1 FROM adoptions WHERE animal_id = ?", (animal_id,)
                    ).fetchone()
                    if has_adoption:
                        raise ConflictError("An adopted animal cannot be marked as available or unavailable.")
                connection.execute(
                    """UPDATE animals SET name=?, species=?, breed=?, age_years=?,
                       gender=?, description=?, status=?, image_path=?
                       WHERE animal_id=?""",
                    (name, species, breed, age_years, gender, description, status,
                     new_image_path or old_image_path, animal_id)
                )
        except Exception:
            if new_image_path:
                delete_stored_image(new_image_path)
            raise

        if new_image_path and old_image_path:
            delete_stored_image(old_image_path)

    def get_animal(self, current_user, animal_id):
        require_role(current_user, {"admin", "staff", "applicant"})
        with database_connection() as connection:
            return fetch_one(connection, "SELECT * FROM animals WHERE animal_id = ?",
                             (int(animal_id),))

    def list_animals(self, current_user, search="", status=None, species=None):
        require_role(current_user, {"admin", "staff", "applicant"})
        clauses, params = [], []
        if current_user["role"] == "applicant":
            clauses.append("status = 'Available'")
        if search:
            clauses.append("(name LIKE ? OR species LIKE ? OR breed LIKE ?)")
            pattern = f"%{search.strip()}%"
            params.extend([pattern, pattern, pattern])
        if status:
            if status not in {"Available", "Adopted", "Unavailable"}:
                raise ValidationError("Invalid animal status filter.")
            clauses.append("status = ?")
            params.append(status)
        if species:
            clauses.append("species = ?")
            params.append(species.strip())
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        with database_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM animals" + where + " ORDER BY created_at DESC",
                params
            ).fetchall()
            return rows_to_dicts(rows)

    def delete_animal(self, current_user, animal_id):
        require_role(current_user, {"admin"})
        animal_id = int(animal_id)
        with database_connection() as connection:
            animal = fetch_one(connection, "SELECT image_path FROM animals WHERE animal_id=?",
                                (animal_id,))
            references = connection.execute(
                "SELECT COUNT(*) AS total FROM applications WHERE animal_id=?",
                (animal_id,)
            ).fetchone()["total"]
            if references:
                raise ConflictError("This animal has application history. Mark it Unavailable instead of deleting it.")
            connection.execute("DELETE FROM medical_records WHERE animal_id=?", (animal_id,))
            connection.execute("DELETE FROM animals WHERE animal_id=?", (animal_id,))
        if animal["image_path"]:
            delete_stored_image(animal["image_path"])
