import uuid
from pathlib import Path

from fastapi import HTTPException

# Largest file we accept (10 MB).
MAX_UPLOAD_BYTES = 10 * 1024 * 1024

# How each file type must begin. Checking this stops a renamed file
# (for example a .exe renamed to .pdf) from being accepted.
FILE_SIGNATURES = {
    ".pdf": [b"%PDF-"],
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
}

CHUNK_SIZE = 1024 * 1024  # read in 1 MB pieces


def save_upload_safely(
    fileobj,
    filename,
    allowed_extensions,
    upload_dir: Path,
    max_bytes: int = MAX_UPLOAD_BYTES,
) -> Path:
    """
    Save an uploaded file safely and return the path it was saved to.

    - The saved name is random; the user's filename is never used in a path.
    - The file is rejected if it is empty, too large, has a disallowed
      extension, or does not start like a real file of that type.
    - A rejected file is deleted, so nothing is left behind.
    """

    # The extension is read only to decide the file type.
    extension = Path(str(filename or "")).suffix.lower()

    if extension not in allowed_extensions:
        allowed = ", ".join(sorted(allowed_extensions))
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed types: {allowed}."
        )

    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_path = upload_dir / f"{uuid.uuid4().hex}{extension}"

    total_bytes = 0
    first_bytes = b""

    try:
        with safe_path.open("wb") as buffer:
            while True:
                chunk = fileobj.read(CHUNK_SIZE)
                if not chunk:
                    break

                if not first_bytes:
                    first_bytes = chunk[:16]

                total_bytes += len(chunk)
                if total_bytes > max_bytes:
                    raise HTTPException(
                        status_code=413,
                        detail=(
                            "File is too large. Maximum size is "
                            f"{max_bytes // (1024 * 1024)} MB."
                        )
                    )

                buffer.write(chunk)

        if total_bytes == 0:
            raise HTTPException(status_code=400, detail="The uploaded file is empty.")

        signatures = FILE_SIGNATURES.get(extension, [])
        if signatures and not any(first_bytes.startswith(s) for s in signatures):
            raise HTTPException(
                status_code=400,
                detail="The file content does not match its file type."
            )

    except Exception:
        # Any problem: remove the partly saved file, then pass the error on.
        if safe_path.exists():
            safe_path.unlink()
        raise

    return safe_path