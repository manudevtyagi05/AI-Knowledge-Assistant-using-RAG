from pathlib import Path
from uuid import uuid4


def generate_id() -> str:
    return str(uuid4())


def ensure_directory(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def get_file_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def clean_text(text: str) -> str:
    if not text:
        return ""

    text = text.replace("\x00", " ")
    text = text.replace("\r", "\n")

    lines = [line.strip() for line in text.split("\n")]
    lines = [line for line in lines if line]

    cleaned = " ".join(lines)
    cleaned = " ".join(cleaned.split())

    return cleaned.strip()
