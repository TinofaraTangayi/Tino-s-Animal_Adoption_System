from pathlib import Path
from uuid import uuid4
import shutil
from .database import PROJECT_DIR
from .exceptions import ValidationError

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_IMAGE_SIZE = 8 * 1024 * 1024  # 8 MB


def save_animal_image(source_path):
    """Copy an image into PawCare's assets folder and return its relative path.

    The GUI can obtain source_path using tkinter.filedialog.askopenfilename().
    """
    source = Path(source_path).expanduser().resolve()
    if not source.is_file():
        raise ValidationError("The selected image file does not exist.")
    if source.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValidationError("Use a JPG, PNG, GIF or WEBP image.")
    if source.stat().st_size > MAX_IMAGE_SIZE:
        raise ValidationError("Image must be 8 MB or smaller.")

    destination_dir = PROJECT_DIR / "assets" / "animals"
    destination_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{source.suffix.lower()}"
    destination = destination_dir / filename
    shutil.copy2(source, destination)
    return str(destination.relative_to(PROJECT_DIR))


def delete_stored_image(relative_path):
    """Delete an image only if its resolved path is inside PawCare's image folder."""
    if not relative_path:
        return
    image_root = (PROJECT_DIR / "assets" / "animals").resolve()
    candidate = (PROJECT_DIR / relative_path).resolve()
    if image_root not in candidate.parents:
        raise ValidationError("Refusing to delete a file outside the animal image folder.")
    if candidate.is_file():
        candidate.unlink()
