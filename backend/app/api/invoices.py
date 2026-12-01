from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from app.services.document_processor import extract_text_from_pdf
from app.services.invoice_extractor import extract_invoice_data
from app.services.invoice_validator import validate_invoice
from app.services.accounting_classifier import classify_invoice
from app.services.voucher_generator import generate_purchase_voucher
import shutil
import uuid

router = APIRouter(prefix="/api/invoices", tags=["Invoices"])

# Temporary storage for vouchers awaiting review.
# Data will be lost when the backend restarts.
voucher_reviews = {}

UPLOAD_DIR = Path("uploads/invoices")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_invoice(file: UploadFile = File(...)):
    allowed_extensions = {".pdf", ".png", ".jpg", ".jpeg"}

    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, PNG, JPG and JPEG files are supported."
        )

    file_path = UPLOAD_DIR / file.filename

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "Invoice uploaded successfully",
        "filename": file.filename,
        "file_path": str(file_path)
    }

@router.post("/extract-text")
async def extract_invoice_text(file: UploadFile = File(...)):
    allowed_extensions = {".pdf"}

    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported for text extraction."
        )

    temp_path = UPLOAD_DIR / f"temp_{file.filename}"

    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        extracted_text = extract_text_from_pdf(str(temp_path))

        return {
            "filename": file.filename,
            "text": extracted_text,
            "character_count": len(extracted_text)
        }

    finally:
        if temp_path.exists():
            temp_path.unlink()


@router.post("/extract-data")
async def extract_invoice_data_endpoint(file: UploadFile = File(...)):

    allowed_extensions = {".pdf"}

    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    temp_path = UPLOAD_DIR / f"temp_{file.filename}"

    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        extracted_text = extract_text_from_pdf(str(temp_path))

        invoice_data = extract_invoice_data(extracted_text)

        validation_result = validate_invoice(invoice_data)

        classification_result = classify_invoice(invoice_data)

        return {
            "filename": file.filename,
            "invoice_data": invoice_data,
            "validation": validation_result
        }

    finally:
        if temp_path.exists():
            temp_path.unlink()




@router.post("/generate-voucher")
async def generate_voucher(invoice: dict):
    """Generate a purchase voucher and submit it for human review."""

    voucher = generate_purchase_voucher(invoice)

    total_debit = round(float(voucher.get("total_debit", 0)), 2)
    total_credit = round(float(voucher.get("total_credit", 0)), 2)
    balanced = total_debit == total_credit

    review_id = str(uuid.uuid4())

    voucher_reviews[review_id] = {
        "review_id": review_id,
        "approval_status": "PENDING_REVIEW",
        "voucher": voucher,
        "balanced": balanced,
        "total_debit": total_debit,
        "total_credit": total_credit,
        "rejection_reason": None,
    }

    return {
        "status": "success",
        **voucher_reviews[review_id],
    }


@router.post("/{review_id}/approve")
async def approve_voucher(review_id: str):
    review = voucher_reviews.get(review_id)

    if review is None:
        raise HTTPException(status_code=404, detail="Voucher review not found.")

    if review["approval_status"] != "PENDING_REVIEW":
        raise HTTPException(
            status_code=400,
            detail="This voucher has already been reviewed."
        )

    if not review["balanced"]:
        raise HTTPException(
            status_code=400,
            detail="Cannot approve an unbalanced voucher."
        )

    review["approval_status"] = "APPROVED"

    return {
        "message": "Voucher approved successfully.",
        "review_id": review_id,
        "approval_status": review["approval_status"],
    }


@router.post("/{review_id}/reject")
async def reject_voucher(review_id: str, reason: str):
    review = voucher_reviews.get(review_id)

    if review is None:
        raise HTTPException(status_code=404, detail="Voucher review not found.")

    if review["approval_status"] != "PENDING_REVIEW":
        raise HTTPException(
            status_code=400,
            detail="This voucher has already been reviewed."
        )

    if not reason.strip():
        raise HTTPException(
            status_code=400,
            detail="A rejection reason is required."
        )

    review["approval_status"] = "REJECTED"
    review["rejection_reason"] = reason.strip()

    return {
        "message": "Voucher rejected.",
        "review_id": review_id,
        "approval_status": review["approval_status"],
        "rejection_reason": review["rejection_reason"],
    }


@router.post("/process")
async def process_invoice(file: UploadFile = File(...)):
    """Extract invoice data, validate it, and prepare a voucher for review."""

    allowed_extensions = {".pdf"}
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported for processing."
        )

    temp_path = UPLOAD_DIR / f"temp_{uuid.uuid4().hex}_{Path(file.filename).name}"

    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        extracted_text = extract_text_from_pdf(str(temp_path))
        invoice_data = extract_invoice_data(extracted_text)
        validation_result = validate_invoice(invoice_data)
        classification_result = classify_invoice(invoice_data)

        voucher = generate_purchase_voucher(invoice_data)

        total_debit = round(float(voucher.get("total_debit", 0)), 2)
        total_credit = round(float(voucher.get("total_credit", 0)), 2)
        balanced = (
            round(total_debit, 2) == round(total_credit, 2)
            and total_debit > 0
        )

        review_id = str(uuid.uuid4())

        voucher_reviews[review_id] = {
            "review_id": review_id,
            "approval_status": "PENDING_REVIEW",
            "invoice_data": invoice_data,
            "validation": validation_result,
            "classification": classification_result,
            "voucher": voucher,
            "balanced": balanced,
            "total_debit": total_debit,
            "total_credit": total_credit,
            "rejection_reason": None,
        }

        return {
            "status": "success",
            **voucher_reviews[review_id],
        }

    finally:
        if temp_path.exists():
            temp_path.unlink()

