import { useState } from "react";
import { API_URL } from "../config";

function InvoiceBooking() {
    const [file, setFile] = useState(null);
    const [message, setMessage] = useState("");
    const [processing, setProcessing] = useState(false);
    const [review, setReview] = useState(null);
    const [reviewing, setReviewing] = useState(false);
    const [rejectionReason, setRejectionReason] = useState("");

    const handleFileChange = (event) => {
        const selectedFile = event.target.files?.[0];

        if (!selectedFile) return;

        if (!selectedFile.name.toLowerCase().endsWith(".pdf")) {
            setFile(null);
            setReview(null);
            setMessage("Please select a PDF invoice.");
            event.target.value = "";
            return;
        }

        setFile(selectedFile);
        setReview(null);
        setRejectionReason("");
        setMessage("");
    };

    const handleProcessInvoice = async () => {
        if (!file) {
            setMessage("Please select a PDF invoice first.");
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        setProcessing(true);
        setMessage("");
        setReview(null);

        try {
            const response = await fetch(
                `${API_URL}/api/invoices/process`,
                {
                    method: "POST",
                    body: formData,
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    typeof data.detail === "string"
                        ? data.detail
                        : "Invoice processing failed."
                );
            }

            setReview(data);
            setMessage("Invoice processed successfully. Please review the results.");
        } catch (error) {
            setMessage(`Error: ${error.message}`);
        } finally {
            setProcessing(false);
        }
    };

    const handleReviewDecision = async (decision) => {
        if (!review?.review_id) {
            setMessage("Review ID is missing. Please process the invoice again.");
            return;
        }

        if (decision === "reject" && !rejectionReason.trim()) {
            setMessage("Please enter a reason for rejection.");
            return;
        }

        setReviewing(true);
        setMessage("");

        try {
            const url = `${API_URL}/api/invoices/${review.review_id}/${decision}`;
            const options = { method: "POST" };

            if (decision === "reject") {
                options.headers = { "Content-Type": "application/json" };
                options.body = JSON.stringify({
                    reason: rejectionReason.trim(),
                });
            }

            const response = await fetch(url, options);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    typeof data.detail === "string"
                        ? data.detail
                        : "Review action failed."
                );
            }

            setReview((previous) => ({
                ...previous,
                approval_status: data.approval_status,
                rejection_reason: data.rejection_reason ?? previous.rejection_reason,
            }));

            setMessage(
                data.message ||
                `Voucher ${decision === "approve" ? "approved" : "rejected"} successfully.`
            );
        } catch (error) {
            setMessage(`Error: ${error.message}`);
        } finally {
            setReviewing(false);
        }
    };

    const formatAmount = (amount) =>
        Number(amount ?? 0).toLocaleString("en-IN", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        });

    const invoice = review?.invoice_data;
    const validation = review?.validation;
    const classification = review?.classification;
    const voucher = review?.voucher;

    return (
        <div className="invoice-page">
            <div className="page-header">
                <h2>Invoice Booking</h2>
                <p>
                    Upload an invoice, extract its details, validate the data,
                    and prepare a purchase voucher for human review.
                </p>
            </div>

            <div className="upload-card">
                <h3>Process Invoice</h3>
                <p className="upload-description">
                    Select a PDF invoice. FinMate will extract its details,
                    run validation checks, classify accounts, and generate a
                    proposed purchase voucher.
                </p>

                <div className="file-input-area">
                    <input
                        type="file"
                        accept=".pdf,application/pdf"
                        onChange={handleFileChange}
                    />
                </div>

                {file && (
                    <div className="selected-file">
                        <strong>Selected file:</strong>
                        <span>{file.name}</span>
                    </div>
                )}

                <button
                    className="upload-button"
                    onClick={handleProcessInvoice}
                    disabled={processing || !file}
                >
                    {processing ? "Processing Invoice..." : "Process Invoice"}
                </button>
            </div>

            {review && (
                <>
                    <div className="upload-card">
                        <h3>Extracted Invoice Details</h3>

                        <p>
                            <strong>Vendor:</strong>{" "}
                            {invoice?.vendor_name || "Not detected"}
                        </p>
                        <p>
                            <strong>GSTIN:</strong>{" "}
                            {invoice?.gstin || "Not detected"}
                        </p>
                        <p>
                            <strong>Invoice Number:</strong>{" "}
                            {invoice?.invoice_number || "Not detected"}
                        </p>
                        <p>
                            <strong>Invoice Date:</strong>{" "}
                            {invoice?.invoice_date || "Not detected"}
                        </p>
                        <p>
                            <strong>Due Date:</strong>{" "}
                            {invoice?.due_date || "Not detected"}
                        </p>
                        <p>
                            <strong>Taxable Amount:</strong> ₹
                            {formatAmount(invoice?.taxable_amount)}
                        </p>
                        <p>
                            <strong>CGST:</strong> ₹
                            {formatAmount(invoice?.cgst)}
                        </p>
                        <p>
                            <strong>SGST:</strong> ₹
                            {formatAmount(invoice?.sgst)}
                        </p>
                        <p>
                            <strong>IGST:</strong> ₹
                            {formatAmount(invoice?.igst)}
                        </p>
                        <p>
                            <strong>Invoice Total:</strong> ₹
                            {formatAmount(invoice?.total_amount)}
                        </p>
                    </div>

                    <div className="upload-card">
                        <h3>Invoice Validation</h3>

                        <p>
                            <strong>Overall Status:</strong>{" "}
                            {validation?.status || "Not available"}
                        </p>
                        <p>
                            <strong>Checks Passed:</strong>{" "}
                            {validation?.passed_checks ?? 0}/
                            {validation?.total_checks ?? 0}
                        </p>
                        <p>
                            <strong>Checks Failed:</strong>{" "}
                            {validation?.failed_checks ?? 0}
                        </p>

                        {validation?.checks?.length > 0 && (
                            <table>
                                <thead>
                                    <tr>
                                        <th>Validation Check</th>
                                        <th>Status</th>
                                        <th>Details</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {validation.checks.map((check, index) => (
                                        <tr key={`${check.check}-${index}`}>
                                            <td>{check.check}</td>
                                            <td>{check.status}</td>
                                            <td>{check.details}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        )}
                    </div>

                    <div className="upload-card">
                        <h3>Account Classification</h3>

                        <p>
                            <strong>Classification Status:</strong>{" "}
                            {classification?.classification_status || "Not available"}
                        </p>
                        <p>
                            <strong>Vendor Account:</strong>{" "}
                            {classification?.vendor_account || "Not classified"}
                        </p>
                        <p>
                            <strong>Expense Account:</strong>{" "}
                            {classification?.expense_account || "Not classified"}
                        </p>
                        <p>
                            <strong>Expense Amount:</strong> ₹
                            {formatAmount(classification?.expense_amount)}
                        </p>

                        {classification?.tax_accounts?.length > 0 && (
                            <>
                                <h4>Tax Accounts</h4>
                                <table>
                                    <thead>
                                        <tr>
                                            <th>Account</th>
                                            <th>Amount (₹)</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {classification.tax_accounts.map(
                                            (account, index) => (
                                                <tr key={`${account.account}-${index}`}>
                                                    <td>{account.account}</td>
                                                    <td>{formatAmount(account.amount)}</td>
                                                </tr>
                                            )
                                        )}
                                    </tbody>
                                </table>
                            </>
                        )}
                    </div>

                    <div className="upload-card">
                        <h3>Purchase Voucher Review</h3>

                        <p>
                            <strong>Approval Status:</strong>{" "}
                            {review.approval_status}
                        </p>
                        <p>
                            <strong>Voucher Type:</strong>{" "}
                            {voucher?.voucher_type || "Purchase"}
                        </p>
                        <p>
                            <strong>Total Debit:</strong> ₹
                            {formatAmount(review.total_debit)}
                        </p>
                        <p>
                            <strong>Total Credit:</strong> ₹
                            {formatAmount(review.total_credit)}
                        </p>
                        <p>
                            <strong>Balanced:</strong>{" "}
                            {review.balanced ? "Yes" : "No"}
                        </p>

                        {voucher?.entries?.length > 0 && (
                            <table>
                                <thead>
                                    <tr>
                                        <th>Ledger</th>
                                        <th>Debit (₹)</th>
                                        <th>Credit (₹)</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {voucher.entries.map((entry, index) => (
                                        <tr key={`${entry.ledger}-${index}`}>
                                            <td>{entry.ledger}</td>
                                            <td>{formatAmount(entry.debit)}</td>
                                            <td>{formatAmount(entry.credit)}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        )}

                        {review.approval_status === "PENDING_REVIEW" && (
                            <div style={{ marginTop: "20px" }}>
                                <button
                                    className="upload-button"
                                    onClick={() => handleReviewDecision("approve")}
                                    disabled={
                                        reviewing ||
                                        !review.balanced ||
                                        validation?.status !== "VALID" ||
                                        classification?.classification_status !== "CLASSIFIED"
                                    }
                                >
                                    {reviewing ? "Please wait..." : "Approve Voucher"}
                                </button>

                                <div style={{ marginTop: "16px" }}>
                                    <label htmlFor="rejection-reason">
                                        Rejection Reason
                                    </label>
                                    <input
                                        id="rejection-reason"
                                        type="text"
                                        value={rejectionReason}
                                        onChange={(event) =>
                                            setRejectionReason(event.target.value)
                                        }
                                        placeholder="Explain why this voucher is rejected"
                                    />

                                    <button
                                        className="upload-button"
                                        onClick={() => handleReviewDecision("reject")}
                                        disabled={reviewing}
                                    >
                                        Reject Voucher
                                    </button>
                                </div>
                            </div>
                        )}

                        {review.rejection_reason && (
                            <p>
                                <strong>Rejection Reason:</strong>{" "}
                                {review.rejection_reason}
                            </p>
                        )}
                    </div>
                </>
            )}

            {message && (
                <div className="upload-message" role="status">
                    {message}
                </div>
            )}

            <div className="process-info">
                <h3>Processing Workflow</h3>
                <div className="workflow-steps">
                    <div>
                        <strong>1. Upload</strong>
                        <span>Select PDF invoice</span>
                    </div>
                    <div>
                        <strong>2. Extract</strong>
                        <span>Read invoice details</span>
                    </div>
                    <div>
                        <strong>3. Validate</strong>
                        <span>Check invoice data</span>
                    </div>
                    <div>
                        <strong>4. Classify</strong>
                        <span>Identify accounts</span>
                    </div>
                    <div>
                        <strong>5. Review</strong>
                        <span>Human approval</span>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default InvoiceBooking;
