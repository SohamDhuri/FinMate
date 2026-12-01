def classify_invoice(invoice: dict) -> dict:
    """
    Classify a validated invoice into accounting categories.
    """

    vendor_name = invoice.get("vendor_name")
    taxable_amount = invoice.get("taxable_amount", 0)
    cgst = invoice.get("cgst", 0) or 0
    sgst = invoice.get("sgst", 0) or 0
    igst = invoice.get("igst", 0) or 0

    # -------------------------------------------------
    # Expense classification
    # -------------------------------------------------

    # Initial prototype rule:
    # Office supplies are classified as Office Supplies A/c.
    expense_account = "Office Supplies A/c"

    # -------------------------------------------------
    # Tax classification
    # -------------------------------------------------

    tax_accounts = []

    if cgst > 0:
        tax_accounts.append({
            "account": "Input CGST A/c",
            "amount": cgst
        })

    if sgst > 0:
        tax_accounts.append({
            "account": "Input SGST A/c",
            "amount": sgst
        })

    if igst > 0:
        tax_accounts.append({
            "account": "Input IGST A/c",
            "amount": igst
        })

    # -------------------------------------------------
    # Classification result
    # -------------------------------------------------

    return {
        "vendor_account": vendor_name,
        "expense_account": expense_account,
        "expense_amount": taxable_amount,
        "tax_accounts": tax_accounts,
        "classification_status": "CLASSIFIED"
    }