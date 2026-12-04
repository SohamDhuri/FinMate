"""
Tests for exact money handling (Decimal), rounding, and the paise tolerance.
"""

from decimal import Decimal

from app.services.money import to_money, money_or_zero
from app.services.invoice_extractor import extract_invoice_data
from app.services.invoice_validator import validate_invoice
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


# ---------- Reading amounts ----------

def test_commas_and_rupee_sign_are_ignored():
    assert to_money("₹11,800.00") == Decimal("11800.00")


def test_missing_or_unreadable_amounts_give_none():
    assert to_money(None) is None
    assert to_money("") is None
    assert to_money("not a number") is None


def test_money_or_zero_turns_missing_into_zero():
    assert money_or_zero(None) == Decimal("0.00")
    assert money_or_zero("abc") == Decimal("0.00")


# ---------- Rounding ----------

def test_half_a_paisa_rounds_up():
    assert to_money("0.005") == Decimal("0.01")
    assert to_money("1234.565") == Decimal("1234.57")


def test_float_input_is_rounded_the_way_people_expect():
    # With plain floats, round(2.675, 2) gives 2.67. Money should give 2.68.
    assert to_money(2.675) == Decimal("2.68")


# ---------- The classic float problem ----------

def test_point_one_plus_point_two_is_exactly_point_three():
    invoice = {
        "vendor_name": "V", "taxable_amount": 0.1, "cgst": 0.2,
        "sgst": None, "igst": None, "total_amount": 0.3,
    }
    voucher = generate_purchase_voucher(invoice)
    assert voucher["total_debit"] == Decimal("0.30")
    assert voucher["total_credit"] == Decimal("0.30")
    assert voucher["balanced"] is True


def test_ten_small_amounts_add_up_exactly():
    assert sum((to_money(0.1) for _ in range(10)), Decimal("0.00")) == Decimal("1.00")


def test_many_voucher_lines_still_balance_in_approval_check():
    entries = [{"ledger": f"L{i}", "debit": 0.1, "credit": 0} for i in range(50)]
    entries.append({"ledger": "Vendor", "debit": 0, "credit": 5.00})
    review = {
        "validation": {"status": "VALID"},
        "classification": {"classification_status": "CLASSIFIED"},
        "voucher": {"entries": entries},
    }
    assert get_approval_blockers(review) == []


# ---------- Amounts are exact Decimals end to end ----------

def test_extracted_and_voucher_amounts_are_decimals():
    invoice = extract_invoice_data(NORMAL)
    assert isinstance(invoice["taxable_amount"], Decimal)
    voucher = generate_purchase_voucher(invoice)
    assert voucher["total_debit"] == Decimal("11800.00")
    assert all(isinstance(e["debit"], Decimal) for e in voucher["entries"])


# ---------- The one-paisa tolerance in validation ----------

def test_one_paisa_difference_is_accepted():
    text = NORMAL.replace("11,800.00", "11,800.01")
    assert validate_invoice(extract_invoice_data(text))["status"] == "VALID"


def test_two_paisa_difference_is_flagged():
    text = NORMAL.replace("11,800.00", "11,800.02")
    assert validate_invoice(extract_invoice_data(text))["status"] == "REQUIRES_REVIEW"