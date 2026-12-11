from pawcare_backend import initialize_database, AuthService, AnimalService, AdoptionService, ReportService
from pathlib import Path

def run_smoke_test():
    initialize_database()
    auth = AuthService()
    # This test expects an administrator account to have been created first.
    print("Database initialized successfully.")
    print("Backend imports are working.")
    print("Run create_admin.py to create your first administrator.")

if __name__ == "__main__":
    run_smoke_test()
