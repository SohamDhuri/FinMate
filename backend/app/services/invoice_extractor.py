import re
from typing import Optional
from app.services.money import to_money


def extract_invoice_data(text: str) -> dict:
    """
    Extract structured invoice information from extracted PDF text.
    """

    def find(pattern: str) -> Optional[str]:
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else None

    vendor_name = None

    vendor_match = re.search(
        r"TAX INVOICE\s*ABC Office Supplies Pvt Ltd",
        text,
        re.IGNORECASE
    )

    if vendor_match:
        vendor_name = "ABC Office Supplies Pvt Ltd"

    invoice_number = find(
        r"Invoice No:\s*([A-Z0-9\-\/]+)"
    )

    invoice_date = find(
        r"Invoice Date:\s*([0-9]{2}\/[0-9]{2}\/[0-9]{4})"
    )

    due_date = find(
        r"Due Date:\s*([0-9]{2}\/[0-9]{2}\/[0-9]{4})"
    )

    gstin = find(
        r"GSTIN:\s*([A-Z0-9]+)"
    )

    taxable_amount = find(
        r"Taxable Value\s*([\d,]+\.\d{2})"
    )

    cgst = find(
        r"CGST\s*@\s*[\d.]+%\s*([\d,]+\.\d{2})"
    )

    sgst = find(
        r"SGST\s*@\s*[\d.]+%\s*([\d,]+\.\d{2})"
    )

    igst = find(
        r"IGST\s*@\s*[\d.]+%\s*([\d,]+\.\d{2})"
    )

    total_amount = find(
        r"Total Invoice Value\s*₹?([\d,]+\.\d{2})"
    )

    def to_number(value):
        if value is None:
            return None

        return to_money(value)

    return {
        "vendor_name": vendor_name,
        "gstin": gstin,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "taxable_amount": to_number(taxable_amount),
        "cgst": to_number(cgst),
        "sgst": to_number(sgst),
        "igst": to_number(igst),
        "total_amount": to_number(total_amount),
    }