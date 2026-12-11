from getpass import getpass
from pawcare_backend import initialize_database, AuthService

def main():
    initialize_database()
    username = input("New administrator username: ").strip()
    password = getpass("New administrator password (at least 8 characters): ")
    confirmation = getpass("Confirm password: ")

    if password != confirmation:
        print("Passwords do not match.")
        return

    service = AuthService()
    try:
        user_id = service.create_staff_account(
            {"user_id": None, "role": "admin"},
            username,
            password,
            role="admin"
        )
        print(f"Administrator account created. User ID: {user_id}")
    except Exception as error:
        print(f"Could not create administrator: {error}")

if __name__ == "__main__":
    main()
