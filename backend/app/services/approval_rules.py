from app.services.money import ZERO, money_or_zero

def get_approval_blockers(review: dict) -> list:
    """
    Decide whether a voucher review is allowed to be approved.

    Returns a list of plain-English reasons that block approval.
    An empty list means approval is allowed.

    The server must not trust the web page (or any stored flag) to have
    done these checks, so everything is re-checked here from the data.
    """

    blockers = []

    # 1. The invoice must have passed validation.
    validation = review.get("validation")
    if not validation:
        blockers.append("Invoice validation has not been run for this voucher.")
    elif validation.get("status") != "VALID":
        blockers.append("Invoice validation did not pass (status is not VALID).")

    # 2. The accounts must have been classified.
    classification = review.get("classification")
    if not classification:
        blockers.append("Accounts have not been classified for this voucher.")
    elif classification.get("classification_status") != "CLASSIFIED":
        blockers.append("Accounts are not classified (status is not CLASSIFIED).")

    # 3. The voucher must balance. Re-add the lines instead of trusting
    #    a stored "balanced" flag.
    voucher = review.get("voucher") or {}
    entries = voucher.get("entries") or []
    total_debit = sum((money_or_zero(e.get("debit")) for e in entries), ZERO)
    total_credit = sum((money_or_zero(e.get("credit")) for e in entries), ZERO)

    if total_debit <= 0:
        blockers.append("Voucher has no amounts to approve.")
    elif total_debit != total_credit:
        blockers.append(
            f"Voucher is not balanced (debit {total_debit:.2f}, "
            f"credit {total_credit:.2f})."
        )

    return blockers