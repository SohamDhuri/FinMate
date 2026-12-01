def generate_purchase_voucher(invoice: dict) -> dict:
    """
    Generate a purchase voucher recommendation
    from validated invoice data.
    """

    vendor_name = invoice.get("vendor_name")
    taxable_amount = float(invoice.get("taxable_amount", 0))
    cgst = float(invoice.get("cgst", 0))
    sgst = float(invoice.get("sgst", 0))
    igst = float(invoice.get("igst", 0))
    total_amount = float(invoice.get("total_amount", 0))

    entries = []

    # Purchase expense
    entries.append({
        "ledger": "Office Supplies A/c",
        "debit": taxable_amount,
        "credit": 0
    })

    # CGST
    if cgst > 0:
        entries.append({
            "ledger": "Input CGST A/c",
            "debit": cgst,
            "credit": 0
        })

    # SGST
    if sgst > 0:
        entries.append({
            "ledger": "Input SGST A/c",
            "debit": sgst,
            "credit": 0
        })

    # IGST
    if igst > 0:
        entries.append({
            "ledger": "Input IGST A/c",
            "debit": igst,
            "credit": 0
        })

    # Vendor payable
    entries.append({
        "ledger": vendor_name,
        "debit": 0,
        "credit": total_amount
    })

    total_debit = sum(entry["debit"] for entry in entries)
    total_credit = sum(entry["credit"] for entry in entries)

    return {
        "voucher_type": "Purchase",
        "vendor": vendor_name,
        "invoice_number": invoice.get("invoice_number"),
        "invoice_date": invoice.get("invoice_date"),
        "entries": entries,
        "total_debit": total_debit,
        "total_credit": total_credit,
        "balanced": round(total_debit, 2) == round(total_credit, 2)
    }