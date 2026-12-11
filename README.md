# PawCare Backend

A modular Python + SQLite backend for a desktop animal adoption management system.

## Requirements

- Python 3.10 or newer
- No third-party packages are required for the backend.

## Project setup

1. Extract the ZIP file.
2. Open the extracted `PawCare` folder in VS Code.
3. Open a terminal in that folder.
4. Run:

```bash
python -c "from pawcare_backend import initialize_database; initialize_database()"
```

This creates `pawcare.db` in the project folder.

## Create the first administrator

Run:

```bash
python create_admin.py
```

Enter an administrator username and a password of at least 8 characters.
There is no hard-coded default administrator password.

## Quick example

```python
from pawcare_backend import (
    initialize_database, AuthService, AnimalService,
    AdoptionService, ReportService
)

initialize_database()

auth = AuthService()
admin = auth.login("your_admin_username", "your_password")

animals = AnimalService()
animal_id = animals.add_animal(
    admin,
    name="Buddy",
    species="Dog",
    breed="Mixed breed",
    age_years=2,
    gender="Male",
    description="Friendly and energetic."
)

# Register an applicant account.
applicant_id = auth.register_applicant(
    username="jane",
    password="JanePassword123",
    full_name="Jane Doe",
    phone="+263 771 000 000",
    email="jane@example.com",
    address="Harare"
)

applicant = auth.login("jane", "JanePassword123")

adoptions = AdoptionService()
application_id = adoptions.submit_application(
    applicant,
    animal_id,
    "I have experience caring for dogs."
)

# Staff/admin review:
adoptions.review_application(
    admin,
    application_id,
    "Approved",
    "Application reviewed and approved."
)

# Dashboard statistics:
reports = ReportService()
print(reports.dashboard_summary(admin))
```

## Backend modules

- `database.py`: SQLite connection and database schema.
- `auth_service.py`: applicant registration, staff accounts, login, password changes and account activation.
- `animal_service.py`: animal CRUD, search, filtering and image paths.
- `applicant_service.py`: applicant profile management.
- `adoption_service.py`: applications, reviews, withdrawals and adoption records.
- `medical_service.py`: animal medical and vaccination records.
- `report_service.py`: dashboard and monthly adoption statistics.
- `image_service.py`: safe copying of animal photographs into `assets/animals/`.

## Image upload

The backend accepts an image file path. The Tkinter interface can select the file with:

```python
from tkinter import filedialog

image_path = filedialog.askopenfilename(
    filetypes=[
        ("Image files", "*.jpg *.jpeg *.png *.gif *.webp")
    ]
)
```

Pass the selected path as `image_source` to `AnimalService.add_animal()` or
`AnimalService.update_animal()`.

## Important design notes

- Passwords are stored as PBKDF2-HMAC-SHA256 hashes with unique random salts.
- SQL statements use parameterized queries.
- Foreign key enforcement is enabled.
- Applicants can only view and withdraw their own applications.
- Only administrators and staff can review applications.
- Only administrators can create staff accounts, deactivate users or delete animal records.
- Approving an application creates an adoption record and marks the animal as adopted in one database transaction.
- Other pending applications for the same animal are automatically rejected after approval.
- Animals with application history should be marked unavailable instead of deleted.

## Current scope

This is the application backend. It does not yet include the Tkinter screens, email/SMS notifications,
automated backups, or a multi-computer network deployment. Those can be added in later development stages.


## Launch the desktop application

After creating the first administrator account, run:

```bash
python create_admin.py
python main.py
```

The Tkinter desktop application includes login, applicant registration, dashboard,
animal management, applicants, adoption applications, adoption records, medical
records, user accounts and reports.

The SQLite database (`pawcare.db`) is created automatically in the project folder.
Keep this file backed up because it contains your system records.

### Animal form layout fix
The add/edit animal window uses a scrollable form area and a fixed bottom action bar, so the **Save animal** and **Cancel** buttons remain visible even when the form content is taller than the window. Photograph selection is retained.

