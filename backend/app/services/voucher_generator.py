from app.services.money import ZERO, money_or_zero


def generate_purchase_voucher(invoice: dict) -> dict:
    """
    Generate a purchase voucher recommendation
    from validated invoice data.
    """

    vendor_name = invoice.get("vendor_name")
    taxable_amount = money_or_zero(invoice.get("taxable_amount"))
    cgst = money_or_zero(invoice.get("cgst"))
    sgst = money_or_zero(invoice.get("sgst"))
    igst = money_or_zero(invoice.get("igst"))
    total_amount = money_or_zero(invoice.get("total_amount"))

    entries = []

    # Purchase expense
    entries.append({
        "ledger": "Office Supplies A/c",
        "debit": taxable_amount,
        "credit": ZERO
    })

    # CGST
    if cgst > 0:
        entries.append({
            "ledger": "Input CGST A/c",
            "debit": cgst,
            "credit": ZERO
        })

    # SGST
    if sgst > 0:
        entries.append({
            "ledger": "Input SGST A/c",
            "debit": sgst,
            "credit": ZERO
        })

    # IGST
    if igst > 0:
        entries.append({
            "ledger": "Input IGST A/c",
            "debit": igst,
            "credit": ZERO
        })

    # Vendor payable
    entries.append({
        "ledger": vendor_name,
        "debit": ZERO,
        "credit": total_amount
    })

    total_debit = sum((entry["debit"] for entry in entries), ZERO)
    total_credit = sum((entry["credit"] for entry in entries), ZERO)

    return {
        "voucher_type": "Purchase",
        "vendor": vendor_name,
        "invoice_number": invoice.get("invoice_number"),
        "invoice_date": invoice.get("invoice_date"),
        "entries": entries,
        "total_debit": total_debit,
        "total_credit": total_credit,
        "balanced": total_debit == total_credit
    }