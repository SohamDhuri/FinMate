"""
Tests for the approval door: the server must refuse to approve anything
that failed validation, is unclassified, or is unbalanced -- no matter
what the web page does.
"""

import asyncio

import pytest
from fastapi import HTTPException

from app.api import invoices
from app.services.invoice_extractor import extract_invoice_data
from app.services.invoice_validator import validate_invoice
from app.services.accounting_classifier import classify_invoice
from app.services.voucher_generator import generate_purchase_voucher
from app.services.approval_rules import get_approval_blockers

HEADER = """TAX INVOICE
ABC Office Supplies Pvt Ltd
GSTIN: 27ABCDE1234F1Z5
Invoice No: INV-2026-001
Invoice Date: 01/12/2026
Due Date: 15/12/2026
"""
NORMAL = HEADER + """Taxable Value 10,000.00
CGST @ 9% 900.00
SGST @ 9% 900.00
IGST @ 0% 0.00
Total Invoice Value 11,800.00
"""
WRONG_TOTAL = NORMAL.replace("11,800.00", "12,500.00")
BAD_GSTIN = NORMAL.replace("27ABCDE1234F1Z5", "BADGSTIN")  # totals still balance


def make_review(text, review_id):
    """Build a review record the same way the /process endpoint does."""
    invoice = extract_invoice_data(text)
    voucher = generate_purchase_voucher(invoice)
    return {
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


def approve(review_id):
    return asyncio.run(invoices.approve_voucher(review_id))


@pytest.fixture(autouse=True)
def empty_review_store():
    invoices.voucher_reviews.clear()
    yield
    invoices.voucher_reviews.clear()


# ---------- The rules themselves ----------

def test_clean_invoice_has_no_blockers():
    assert get_approval_blockers(make_review(NORMAL, "r1")) == []


def test_wrong_total_is_blocked():
    assert get_approval_blockers(make_review(WRONG_TOTAL, "r1")) != []


def test_failed_validation_is_blocked_even_when_voucher_balances():
    review = make_review(BAD_GSTIN, "r1")
    assert review["voucher"]["balanced"] is True  # the old check would pass this
    assert any("validation" in b.lower() for b in get_approval_blockers(review))


def test_forged_balanced_flag_is_ignored():
    review = make_review(WRONG_TOTAL, "r1")
    review["balanced"] = True  # someone lies about it
    assert any("not balanced" in b for b in get_approval_blockers(review))


# ---------- The approve endpoint ----------

def test_clean_invoice_can_be_approved():
    invoices.voucher_reviews["r1"] = make_review(NORMAL, "r1")
    result = approve("r1")
    assert result["approval_status"] == "APPROVED"


def test_wrong_total_cannot_be_approved():
    invoices.voucher_reviews["r1"] = make_review(WRONG_TOTAL, "r1")
    with pytest.raises(HTTPException) as err:
        approve("r1")
    assert err.value.status_code == 400
    assert invoices.voucher_reviews["r1"]["approval_status"] == "PENDING_REVIEW"


def test_failed_validation_cannot_be_approved():
    invoices.voucher_reviews["r1"] = make_review(BAD_GSTIN, "r1")
    with pytest.raises(HTTPException) as err:
        approve("r1")
    assert err.value.status_code == 400
    assert invoices.voucher_reviews["r1"]["approval_status"] == "PENDING_REVIEW"


def test_voucher_without_validation_data_cannot_be_approved():
    # This is what /generate-voucher stores: no validation, no classification.
    review = make_review(NORMAL, "r1")
    del review["validation"]
    del review["classification"]
    invoices.voucher_reviews["r1"] = review
    with pytest.raises(HTTPException) as err:
        approve("r1")
    assert err.value.status_code == 400


def test_already_approved_cannot_be_approved_again():
    invoices.voucher_reviews["r1"] = make_review(NORMAL, "r1")
    approve("r1")
    with pytest.raises(HTTPException) as err:
        approve("r1")
    assert err.value.status_code == 400


def test_unknown_review_id_gives_404():
    with pytest.raises(HTTPException) as err:
        approve("does-not-exist")
    assert err.value.status_code == 404