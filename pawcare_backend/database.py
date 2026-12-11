import sqlite3
from contextlib import contextmanager
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_DIR / "pawcare.db"


def get_connection():
    """Create and return a configured SQLite connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")
    return connection


@contextmanager
def database_connection():
    """Provide a connection that commits on success and rolls back on error."""
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    """Create all PawCare tables if they do not already exist."""
    schema = """
    CREATE TABLE IF NOT EXISTS applicants (
        applicant_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE COLLATE NOCASE,
        address TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE COLLATE NOCASE,
        password_hash TEXT NOT NULL,
        password_salt TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin', 'staff', 'applicant')),
        applicant_id INTEGER UNIQUE,
        is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (applicant_id) REFERENCES applicants(applicant_id)
            ON DELETE RESTRICT,
        CHECK (
            (role = 'applicant' AND applicant_id IS NOT NULL)
            OR (role IN ('admin', 'staff') AND applicant_id IS NULL)
        )
    );

    CREATE TABLE IF NOT EXISTS animals (
        animal_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        species TEXT NOT NULL,
        breed TEXT,
        age_years REAL NOT NULL DEFAULT 0 CHECK(age_years >= 0),
        gender TEXT NOT NULL CHECK(gender IN ('Male', 'Female', 'Unknown')),
        description TEXT,
        image_path TEXT,
        status TEXT NOT NULL DEFAULT 'Available'
            CHECK(status IN ('Available', 'Adopted', 'Unavailable')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS applications (
        application_id INTEGER PRIMARY KEY AUTOINCREMENT,
        animal_id INTEGER NOT NULL,
        applicant_id INTEGER NOT NULL,
        reason TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Pending'
            CHECK(status IN ('Pending', 'Approved', 'Rejected', 'Withdrawn')),
        submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        reviewed_at TEXT,
        reviewed_by INTEGER,
        review_notes TEXT,
        FOREIGN KEY (animal_id) REFERENCES animals(animal_id)
            ON DELETE RESTRICT,
        FOREIGN KEY (applicant_id) REFERENCES applicants(applicant_id)
            ON DELETE RESTRICT,
        FOREIGN KEY (reviewed_by) REFERENCES users(user_id)
            ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS adoptions (
        adoption_id INTEGER PRIMARY KEY AUTOINCREMENT,
        application_id INTEGER NOT NULL UNIQUE,
        animal_id INTEGER NOT NULL UNIQUE,
        applicant_id INTEGER NOT NULL,
        adoption_date TEXT NOT NULL DEFAULT (date('now')),
        notes TEXT,
        FOREIGN KEY (application_id) REFERENCES applications(application_id)
            ON DELETE RESTRICT,
        FOREIGN KEY (animal_id) REFERENCES animals(animal_id)
            ON DELETE RESTRICT,
        FOREIGN KEY (applicant_id) REFERENCES applicants(applicant_id)
            ON DELETE RESTRICT
    );

    CREATE TABLE IF NOT EXISTS medical_records (
        record_id INTEGER PRIMARY KEY AUTOINCREMENT,
        animal_id INTEGER NOT NULL,
        record_type TEXT NOT NULL,
        description TEXT NOT NULL,
        record_date TEXT NOT NULL,
        next_due_date TEXT,
        veterinarian TEXT,
        FOREIGN KEY (animal_id) REFERENCES animals(animal_id)
            ON DELETE RESTRICT
    );

    CREATE INDEX IF NOT EXISTS idx_animals_status ON animals(status);
    CREATE INDEX IF NOT EXISTS idx_applications_status ON applications(status);
    CREATE INDEX IF NOT EXISTS idx_applications_animal ON applications(animal_id);
    CREATE INDEX IF NOT EXISTS idx_medical_animal ON medical_records(animal_id);
    """
    connection = get_connection()
    try:
        connection.executescript(schema)
        connection.commit()
    finally:
        connection.close()
