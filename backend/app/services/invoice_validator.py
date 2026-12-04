from decimal import Decimal
from app.services.money import to_money, money_or_zero
from datetime import datetime


def validate_invoice(invoice: dict) -> dict:
    """
    Validate extracted invoice data using deterministic accounting rules.
    """

    checks = []

    def add_check(name: str, passed: bool, details: str):
        checks.append({
            "check": name,
            "status": "PASS" if passed else "FAIL",
            "details": details
        })

    # 1. Required fields
    required_fields = [
        "vendor_name",
        "gstin",
        "invoice_number",
        "invoice_date",
        "taxable_amount",
        "total_amount"
    ]

    missing_fields = [
        field for field in required_fields
        if not invoice.get(field)
    ]

    add_check(
        "Required Fields",
        len(missing_fields) == 0,
        "All required fields are present."
        if not missing_fields
        else f"Missing fields: {', '.join(missing_fields)}"
    )

    # 2. Invoice date
    invoice_date = invoice.get("invoice_date")

    if invoice_date:
        try:
            datetime.strptime(invoice_date, "%d/%m/%Y")

            add_check(
                "Invoice Date",
                True,
                f"Valid invoice date: {invoice_date}"
            )

        except ValueError:
            add_check(
                "Invoice Date",
                False,
                f"Invalid date format: {invoice_date}"
            )
    else:
        add_check(
            "Invoice Date",
            False,
            "Invoice date is missing."
        )

    # 3. GSTIN format
    gstin = invoice.get("gstin")

    gstin_valid = (
        isinstance(gstin, str)
        and len(gstin) == 15
        and gstin.isalnum()
    )

    add_check(
        "GSTIN Format",
        gstin_valid,
        "GSTIN format appears valid."
        if gstin_valid
        else "GSTIN format is invalid."
    )

    # 4. Invoice total calculation
    taxable = to_money(invoice.get("taxable_amount"))
    cgst = money_or_zero(invoice.get("cgst"))
    sgst = money_or_zero(invoice.get("sgst"))
    igst = money_or_zero(invoice.get("igst"))
    total = to_money(invoice.get("total_amount"))

    if taxable is not None and total is not None:

        calculated_total = taxable + cgst + sgst + igst

        difference = calculated_total - total

        total_valid = abs(difference) <= Decimal("0.01")

        add_check(
            "Invoice Total Calculation",
            total_valid,
            (
                f"Calculated total ₹{calculated_total:.2f} "
                f"matches invoice total ₹{total:.2f}."
                if total_valid
                else
                f"Calculated total ₹{calculated_total:.2f} "
                f"does not match invoice total ₹{total:.2f}. "
                f"Difference: ₹{difference:.2f}"
            )
        )

    else:
        add_check(
            "Invoice Total Calculation",
            False,
            "Insufficient data to calculate invoice total."
        )

    # 5. Taxable amount
    taxable_valid = (
        taxable is not None
        and taxable >= 0
    )

    add_check(
        "Taxable Amount",
        taxable_valid,
        "Taxable amount is valid."
        if taxable_valid
        else "Taxable amount is missing or invalid."
    )

    # Overall result
    failed_checks = [
        check
        for check in checks
        if check["status"] == "FAIL"
    ]

    overall_status = (
        "VALID"
        if not failed_checks
        else "REQUIRES_REVIEW"
    )

    return {
        "status": overall_status,
        "total_checks": len(checks),
        "passed_checks": len(checks) - len(failed_checks),
        "failed_checks": len(failed_checks),
        "checks": checks
    }