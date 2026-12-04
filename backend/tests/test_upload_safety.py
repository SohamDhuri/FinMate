"""
Tests for safe uploads: random filenames, size limit, real file content.
"""

import io

import pytest
from fastapi import HTTPException

from app.services.upload_safety import save_upload_safely

PDF_BYTES = b"%PDF-1.4\n% a tiny pretend pdf\n"
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"fake image data"
PDF_ONLY = {".pdf"}
ANY_INVOICE = {".pdf", ".png", ".jpg", ".jpeg"}


def save(content, filename, tmp_path, allowed=PDF_ONLY, max_bytes=1024):
    return save_upload_safely(io.BytesIO(content), filename, allowed, tmp_path, max_bytes)


def test_valid_pdf_is_saved_with_content_intact(tmp_path):
    path = save(PDF_BYTES, "invoice.pdf", tmp_path)
    assert path.read_bytes() == PDF_BYTES
    assert path.suffix == ".pdf"


def test_valid_png_is_accepted_when_images_are_allowed(tmp_path):
    path = save(PNG_BYTES, "scan.png", tmp_path, allowed=ANY_INVOICE)
    assert path.exists()


def test_unix_style_dangerous_filename_cannot_escape_folder(tmp_path):
    path = save(PDF_BYTES, "../../evil.pdf", tmp_path)
    assert path.parent == tmp_path
    assert "evil" not in path.name


def test_windows_style_dangerous_filename_cannot_escape_folder(tmp_path):
    path = save(PDF_BYTES, "..\\..\\evil.pdf", tmp_path)
    assert path.parent == tmp_path
    assert "evil" not in path.name


def test_same_filename_twice_does_not_overwrite(tmp_path):
    first = save(PDF_BYTES, "invoice.pdf", tmp_path)
    second = save(PDF_BYTES, "invoice.pdf", tmp_path)
    assert first != second
    assert first.exists() and second.exists()


def test_wrong_extension_is_rejected(tmp_path):
    with pytest.raises(HTTPException) as err:
        save(PDF_BYTES, "program.exe", tmp_path)
    assert err.value.status_code == 400


def test_missing_filename_is_rejected(tmp_path):
    with pytest.raises(HTTPException) as err:
        save(PDF_BYTES, None, tmp_path)
    assert err.value.status_code == 400


def test_fake_pdf_is_rejected_and_nothing_is_left_behind(tmp_path):
    with pytest.raises(HTTPException) as err:
        save(b"MZ this is not a pdf", "invoice.pdf", tmp_path)
    assert err.value.status_code == 400
    assert list(tmp_path.iterdir()) == []


def test_empty_file_is_rejected_and_nothing_is_left_behind(tmp_path):
    with pytest.raises(HTTPException) as err:
        save(b"", "invoice.pdf", tmp_path)
    assert err.value.status_code == 400
    assert list(tmp_path.iterdir()) == []


def test_too_large_file_is_rejected_and_nothing_is_left_behind(tmp_path):
    big = PDF_BYTES + b"x" * 5000  # limit is 1024 bytes in these tests
    with pytest.raises(HTTPException) as err:
        save(big, "invoice.pdf", tmp_path)
    assert err.value.status_code == 413
    assert list(tmp_path.iterdir()) == []