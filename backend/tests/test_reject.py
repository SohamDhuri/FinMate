"""
Tests for rejecting a voucher. The reason is sent in the request body
(not in the web address) and must not be blank.
"""

import asyncio

import pytest
from fastapi import HTTPException

from app.api import invoices
from app.services.invoice_extractor import extract_invoice_data
from app.services.invoice_validator import validate_invoice
from app.services.accounting_classifier import classify_invoice
from app.services.voucher_generator import generate_purchase_voucher

NORMAL = """TAX INVOICE
ABC Office Supplies Pvt Ltd
GSTIN: 27ABCDE1234F1Z5
Invoice No: INV-2026-001
Invoice Date: 01/12/2026
Due Date: 15/12/2026
Taxable Value 10,000.00
CGST @ 9% 900.00
SGST @ 9% 900.00
IGST @ 0% 0.00
Total Invoice Value 11,800.00
"""


def add_pending_review(review_id="r1"):
    invoice = extract_invoice_data(NORMAL)
    voucher = generate_purchase_voucher(invoice)
    invoices.voucher_reviews[review_id] = {
        "review_id": review_id,
        "approval_status": "PENDING_REVIEW",
        "invoice_data": invoice,
        "validation": validate_invoice(invoice),
        "classification": classify_invoice(invoice),
        "voucher": voucher,
        "balanced": voucher["balanced"],
        "total_debit": voucher["total_debit"],
        "total_credit": voucher["total_credit"],
        "rejection_reason": None,
    }


def reject(review_id, reason):
    body = invoices.RejectRequest(reason=reason)
    return asyncio.run(invoices.reject_voucher(review_id, body))


@pytest.fixture(autouse=True)
def empty_review_store():
    invoices.voucher_reviews.clear()
    yield
    invoices.voucher_reviews.clear()


def test_reject_records_the_reason():
    add_pending_review()
    result = reject("r1", "Wrong vendor on the invoice")
    assert result["approval_status"] == "REJECTED"
    assert invoices.voucher_reviews["r1"]["rejection_reason"] == "Wrong vendor on the invoice"


def test_reason_with_special_characters_is_kept_exactly():
    add_pending_review()
    reason = "Total ≠ items & tax? 100% wrong; see #4/5 — ₹500 short"
    reject("r1", reason)
    assert invoices.voucher_reviews["r1"]["rejection_reason"] == reason


def test_blank_reason_is_refused_and_status_unchanged():
    add_pending_review()
    with pytest.raises(HTTPException) as err:
        reject("r1", "   ")
    assert err.value.status_code == 400
    assert invoices.voucher_reviews["r1"]["approval_status"] == "PENDING_REVIEW"


def test_already_rejected_cannot_be_rejected_again():
    add_pending_review()
    reject("r1", "First reason")
    with pytest.raises(HTTPException) as err:
        reject("r1", "Second reason")
    assert err.value.status_code == 400
    assert invoices.voucher_reviews["r1"]["rejection_reason"] == "First reason"


def test_approved_voucher_cannot_be_rejected():
    add_pending_review()
    asyncio.run(invoices.approve_voucher("r1"))
    with pytest.raises(HTTPException) as err:
        reject("r1", "Changed my mind")
    assert err.value.status_code == 400
    assert invoices.voucher_reviews["r1"]["approval_status"] == "APPROVED"


def test_unknown_review_id_gives_404():
    with pytest.raises(HTTPException) as err:
        reject("does-not-exist", "Some reason")
    assert err.value.status_code == 404