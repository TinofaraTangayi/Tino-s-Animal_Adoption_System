from .database import database_connection
from .helpers import require_role


class ReportService:
    def dashboard_summary(self, current_user):
        require_role(current_user, {"admin", "staff"})
        with database_connection() as connection:
            animal_counts = {
                row["status"]: row["total"]
                for row in connection.execute(
                    "SELECT status, COUNT(*) AS total FROM animals GROUP BY status"
                ).fetchall()
            }
            application_counts = {
                row["status"]: row["total"]
                for row in connection.execute(
                    "SELECT status, COUNT(*) AS total FROM applications GROUP BY status"
                ).fetchall()
            }
            total_applicants = connection.execute(
                "SELECT COUNT(*) FROM applicants"
            ).fetchone()[0]
            total_adoptions = connection.execute(
                "SELECT COUNT(*) FROM adoptions"
            ).fetchone()[0]

            return {
                "total_animals": sum(animal_counts.values()),
                "available_animals": animal_counts.get("Available", 0),
                "adopted_animals": animal_counts.get("Adopted", 0),
                "unavailable_animals": animal_counts.get("Unavailable", 0),
                "total_applicants": total_applicants,
                "total_applications": sum(application_counts.values()),
                "pending_applications": application_counts.get("Pending", 0),
                "approved_applications": application_counts.get("Approved", 0),
                "rejected_applications": application_counts.get("Rejected", 0),
                "total_adoptions": total_adoptions
            }

    def monthly_adoptions(self, current_user):
        require_role(current_user, {"admin", "staff"})
        with database_connection() as connection:
            rows = connection.execute(
                """SELECT strftime('%Y-%m', adoption_date) AS month,
                          COUNT(*) AS total
                   FROM adoptions
                   GROUP BY strftime('%Y-%m', adoption_date)
                   ORDER BY month"""
            ).fetchall()
            return [dict(row) for row in rows]
