"""
Tests for the invoice pipeline: extract -> validate -> classify -> voucher.

These tests use plain text (what PyMuPDF would read from a PDF), so they
need no PDF files. Run them from the `backend` folder with:  pytest
"""

from app.services.invoice_extractor import extract_invoice_data
from app.services.invoice_validator import validate_invoice
from app.services.accounting_classifier import classify_invoice
from app.services.voucher_generator import generate_purchase_voucher


HEADER = """TAX INVOICE
ABC Office Supplies Pvt Ltd
GSTIN: 27ABCDE1234F1Z5
Invoice No: INV-2026-001
Invoice Date: 01/12/2026
Due Date: 15/12/2026
"""

# Mirrors sample_invoice_1_normal.pdf
NORMAL = HEADER + """Taxable Value 10,000.00
CGST @ 9% 900.00
SGST @ 9% 900.00
IGST @ 0% 0.00
Total Invoice Value 11,800.00
"""

# Mirrors sample_invoice_2_wrong_total.pdf (printed total is wrong)
WRONG_TOTAL = NORMAL.replace("11,800.00", "12,500.00")

# Mirrors sample_invoice_3_igst_only.pdf (no CGST/SGST lines at all)
IGST_ONLY = HEADER + """Taxable Value 10,000.00
IGST @ 18% 1,800.00
Total Invoice Value 11,800.00
"""


def process(text):
    """Run the same steps as the /process endpoint, minus the PDF reading."""
    invoice = extract_invoice_data(text)
    return {
        "invoice": invoice,
        "validation": validate_invoice(invoice),
        "classification": classify_invoice(invoice),
        "voucher": generate_purchase_voucher(invoice),
    }


# ---------- Normal invoice (should keep working) ----------

def test_normal_invoice_extracts_all_fields():
    invoice = extract_invoice_data(NORMAL)
    assert invoice["vendor_name"] == "ABC Office Supplies Pvt Ltd"
    assert invoice["gstin"] == "27ABCDE1234F1Z5"
    assert invoice["invoice_number"] == "INV-2026-001"
    assert invoice["taxable_amount"] == 10000.0
    assert invoice["cgst"] == 900.0
    assert invoice["sgst"] == 900.0
    assert invoice["total_amount"] == 11800.0


def test_normal_invoice_is_valid_and_balanced():
    result = process(NORMAL)
    assert result["validation"]["status"] == "VALID"
    assert result["voucher"]["balanced"] is True
    assert round(result["voucher"]["total_debit"], 2) == 11800.0


# ---------- Wrong total (should be flagged, not approved) ----------

def test_wrong_total_requires_review_and_is_unbalanced():
    result = process(WRONG_TOTAL)
    assert result["validation"]["status"] == "REQUIRES_REVIEW"
    assert result["voucher"]["balanced"] is False


# ---------- IGST-only invoice (this used to crash) ----------

def test_igst_only_invoice_extracts_igst_amount():
    invoice = extract_invoice_data(IGST_ONLY)
    assert invoice["igst"] == 1800.0


def test_igst_only_invoice_processes_without_crashing():
    result = process(IGST_ONLY)
    assert result["validation"]["status"] == "VALID"
    assert result["voucher"]["balanced"] is True


def test_igst_only_voucher_has_igst_ledger_and_no_cgst_sgst():
    ledgers = [e["ledger"] for e in process(IGST_ONLY)["voucher"]["entries"]]
    assert "Input IGST A/c" in ledgers
    assert "Input CGST A/c" not in ledgers
    assert "Input SGST A/c" not in ledgers


# ---------- Missing values must never crash the voucher step ----------

def test_voucher_handles_missing_tax_values():
    invoice = {
        "vendor_name": "Some Vendor",
        "taxable_amount": 1000.0,
        "cgst": None,
        "sgst": None,
        "igst": None,
        "total_amount": 1000.0,
    }
    voucher = generate_purchase_voucher(invoice)
    assert voucher["balanced"] is True


def test_voucher_handles_missing_taxable_and_total():
    invoice = {"vendor_name": "Some Vendor", "taxable_amount": None, "total_amount": None}
    voucher = generate_purchase_voucher(invoice)
    assert voucher["total_debit"] == 0


def test_blank_document_is_sent_to_review_not_crashed():
    result = process("")
    assert result["validation"]["status"] == "REQUIRES_REVIEW"
