# FinMate — Implementation Roadmap

## 1. Introduction

This document tracks the implementation progress and future development milestones of FinMate, an AI-powered accounts automation system.

It provides a structured overview of the project's development journey, from initial planning and application setup to invoice processing, accounting automation, and future intelligent features.

The roadmap distinguishes between:

- Completed implementation
- Current system capabilities
- Pending development
- Long-term enhancements

The document will be updated as new features are implemented.

---

## 2. Project Development Vision

FinMate aims to transform traditional invoice processing into a structured, semi-automated accounting workflow.

The intended system will:

1. Accept invoices in digital document formats.
2. Extract financial and vendor information.
3. Validate invoice information and tax calculations.
4. Understand and classify accounting transactions.
5. Generate double-entry accounting vouchers.
6. Provide a human review and approval mechanism.
7. Maintain invoice history and accounting records.
8. Support future integration with accounting systems.

### Core Design Principle

**Let the AI understand the transaction; let the accounting engine enforce the rules.**

The system is designed to combine intelligent document understanding, deterministic accounting validation, and human approval.

---

## 3. Development Progress Summary

| Development Area | Current Status |
|---|---|
| Project planning | Completed initial planning |
| Git and GitHub setup | Completed |
| Frontend development | Initial implementation completed |
| Backend development | Initial implementation completed |
| PDF text extraction | Implemented |
| Invoice data extraction | Implemented |
| Invoice validation | Implemented |
| Accounting classification | Initial rule-based implementation |
| Voucher generation | Implemented |
| Voucher balancing | Implemented |
| Human review workflow | Initial implementation |
| Database integration | Pending |
| LLM integration | Pending |
| Invoice history | Pending |
| Advanced GST/TDS reconciliation | Pending |
| Approval audit trail | Pending |

---

## 4. Development Phases

### Phase 1 — Project Planning and Environment Setup

**Status: Completed**

Objectives:

- Define the problem statement.
- Identify the objectives of accounting automation.
- Select the initial technology stack.
- Establish the project directory structure.
- Configure the frontend and backend development environments.
- Set up Git and GitHub for version control.

Completed work:

- FinMate project structure created.
- React and Vite frontend initialized.
- Python and FastAPI backend initialized.
- Git repository initialized.
- Public GitHub repository created.
- Initial implementation uploaded to GitHub.

Repository:

https://github.com/SohamDhuri/FinMate

### Phase 2 — Frontend Development

**Status: Initial Implementation Completed**

Objectives:

- Build the main application interface.
- Develop the invoice processing interface.
- Connect frontend components to backend APIs.
- Display invoice information and voucher results.

Completed work:

- React application configured.
- Main application components created.
- Invoice booking and processing page developed.
- API communication integrated with the backend.
- Extracted invoice information displayed.
- Validation results displayed.
- Accounting classification displayed.
- Voucher entries displayed.
- Approval and rejection actions integrated.

Important file:

`frontend/src/pages/InvoiceBooking.jsx`

### Phase 3 — Backend Development

**Status: Initial Implementation Completed**

Objectives:

- Build REST API endpoints.
- Implement modular invoice-processing services.
- Integrate document processing and extraction.
- Implement validation and voucher generation.

Completed work:

- FastAPI application created.
- Invoice API router implemented.
- PDF document processing implemented.
- Invoice data extraction implemented.
- Invoice validation service implemented.
- Accounting classification service implemented.
- Voucher generation service implemented.
- Invoice processing endpoint implemented.

Important backend files:

```text
backend/app/
├── main.py
├── api/
│   └── invoices.py
└── services/
    ├── document_processor.py
    ├── invoice_extractor.py
    ├── invoice_validator.py
    ├── accounting_classifier.py
    └── voucher_generator.py
```

### Phase 4 — End-to-End Invoice Processing

**Status: Initial Workflow Successfully Tested**

The complete invoice processing workflow has been connected to the frontend.

Implemented processing sequence:

1. Upload PDF invoice.
2. Extract PDF text.
3. Identify structured invoice fields.
4. Validate extracted invoice information.
5. Classify the accounting transaction.
6. Generate accounting voucher entries.
7. Create a pending review record.
8. Display results in the frontend.
9. Allow approval or rejection.

#### Sample Invoice Test

The following sample invoice was successfully processed:

| Field | Extracted Value |
|---|---|
| Vendor | ABC Office Supplies Pvt Ltd |
| GSTIN | 27AABCA1234F1Z9 |
| Invoice Number | INV-1045 |
| Invoice Date | 05/10/2026 |
| Due Date | 04/11/2026 |
| Taxable Amount | ₹10,000 |
| CGST | ₹900 |
| SGST | ₹900 |
| IGST | ₹0 |
| Invoice Total | ₹11,800 |

#### Generated Voucher

| Account | Debit | Credit |
|---|---:|---:|
| Office Supplies | ₹10,000 | — |
| Input CGST | ₹900 | — |
| Input SGST | ₹900 | — |
| Vendor Payable | — | ₹11,800 |
| **Total** | **₹11,800** | **₹11,800** |

Observed test results:

- Invoice processing completed successfully.
- Validation checks: 5/5 passed.
- Accounting classification: CLASSIFIED.
- Voucher balancing: ₹11,800 debit and ₹11,800 credit.
- Review workflow: Pending review created.
- Frontend processing: Successfully tested without reported errors.

These results represent the tested sample invoice and do not establish universal extraction or validation accuracy.

### Phase 5 — Human Review and Approval Workflow

**Status: Initial Implementation Completed**

Objectives:

- Introduce human verification before approval.
- Generate unique review identifiers.
- Support approval and rejection actions.
- Maintain review status.

Implemented functionality:

- UUID-based review identifiers.
- Pending review records.
- Approval endpoint.
- Rejection endpoint.
- Rejection reason support.
- Review status management.
- Basic voucher balance checks.

Current limitation:

Review records are stored in a global in-memory Python dictionary:

`voucher_reviews = {}`

This means records are lost when the backend restarts.

Further backend-side enforcement of all validation and classification requirements is also needed.

---

## 5. Current Development Milestone

### Next Milestone — SQLite Database Integration

**Status: Planned / Not Yet Implemented**

The next major development objective is to introduce persistent storage.

#### Objectives

- Store processed invoice information.
- Store generated voucher entries.
- Persist review records.
- Preserve approval and rejection status.
- Retrieve records after backend restarts.

#### Proposed Database Tables

**1. Invoices**

Proposed fields:

- invoice_id
- vendor_name
- vendor_gstin
- invoice_number
- invoice_date
- due_date
- taxable_amount
- cgst
- sgst
- igst
- total_amount
- created_at

**2. Voucher Reviews**

Proposed fields:

- review_id
- invoice_id
- status
- classification
- created_at
- updated_at
- rejection_reason

**3. Voucher Entries**

Proposed fields:

- entry_id
- review_id
- account_name
- debit_amount
- credit_amount

**4. Review History**

Proposed fields:

- history_id
- review_id
- action
- reason
- timestamp

These are proposed database structures and may change during implementation.

#### Completion Criteria

- SQLite database successfully initialized.
- Invoice data persisted.
- Voucher entries persisted.
- Review records persisted.
- Approval and rejection update database records.
- Existing records remain available after backend restart.
- API behavior tested after persistence integration.

---

## 6. Future Development Phases

### Phase 6 — AI and LLM Integration

**Status: Planned**

Objectives:

- Integrate an LLM provider.
- Improve extraction of invoices with varying layouts.
- Handle less structured invoice documents.
- Improve accounting transaction understanding.
- Generate explanations for accounting classifications.

The LLM will assist with understanding invoice content, while deterministic backend logic will continue to enforce accounting rules.

### Phase 7 — Advanced Accounting Validation

**Status: Planned**

Potential enhancements:

- Stronger GST validation.
- CGST, SGST, and IGST consistency checks.
- TDS-related validation.
- Duplicate invoice detection.
- Invoice total reconciliation.
- Vendor GSTIN format validation.
- Improved voucher balancing checks.
- Backend enforcement of approval conditions.

### Phase 8 — Invoice History and Dashboard

**Status: Planned**

Objectives:

- Create an invoice history page.
- Display processed invoices.
- Filter by vendor.
- Filter by invoice date.
- Filter by approval status.
- Display pending, approved, and rejected vouchers.
- Provide summary statistics.

### Phase 9 — Audit Trail and Access Control

**Status: Planned**

Objectives:

- Record approval and rejection events.
- Track timestamps.
- Maintain review history.
- Introduce user authentication.
- Explore role-based permissions.
- Improve application security.

### Phase 10 — Advanced Automation and Integrations

**Status: Future Enhancement**

Potential features:

- Vendor payment follow-up automation.
- Accounting software integrations.
- Automated accounting reports.
- Financial analytics dashboard.
- Batch invoice processing.
- Additional document format support.

---

## 7. Technical Debt and Known Limitations

The following areas require further improvement:

1. Replace in-memory review storage with persistent database storage.
2. Improve extraction reliability across different invoice layouts.
3. Introduce stronger backend validation before approval.
4. Improve error handling for malformed and unsupported PDF files.
5. Implement robust file upload validation.
6. Introduce automated backend and frontend tests.
7. Add structured application logging.
8. Introduce database-backed invoice history.
9. Implement a complete approval audit trail.
10. Improve security and access control.

---

## 8. Testing Strategy

The project will be tested incrementally as development progresses.

### Functional Testing

- PDF invoice upload.
- Text extraction.
- Invoice data extraction.
- Invoice validation.
- Accounting classification.
- Voucher generation.
- Debit and credit balancing.
- Approval workflow.
- Rejection workflow.

### Integration Testing

- Frontend-backend API communication.
- Complete invoice processing.
- Review creation.
- Approval and rejection API behavior.
- Database persistence after integration.

### Reliability Testing

- Invalid PDF uploads.
- Missing invoice fields.
- Incorrect financial values.
- Unbalanced vouchers.
- Duplicate invoices.
- Backend restart and data persistence.
- Unexpected API errors.

---

## 9. Version Control and Development History

Git and GitHub are used to maintain the project's development history.

Repository:

https://github.com/SohamDhuri/FinMate

The initial implementation has been committed and pushed to the public `main` branch.

Future development will use separate, meaningful commits to document implementation milestones.

Suggested commit conventions:

| Type | Purpose |
|---|---|
| `feat:` | New functionality |
| `fix:` | Bug fixes |
| `docs:` | Documentation changes |
| `refactor:` | Code restructuring |
| `test:` | Test additions or improvements |
| `chore:` | Maintenance and configuration |

Example:

```bash
git commit -m "feat: add SQLite persistence for invoice reviews"
```

Only use a commit message after the corresponding implementation has actually been completed.

---

## 10. Current Project Status

FinMate has progressed from initial planning to a working end-to-end invoice processing prototype.

The current implementation demonstrates:

- PDF invoice processing.
- Structured invoice information extraction.
- Invoice validation.
- Accounting classification.
- Voucher generation.
- Double-entry balancing.
- Human review and approval workflow.
- React and FastAPI integration.
- GitHub-based version control.

The next major priority is persistent database storage, followed by stronger validation and AI-assisted invoice understanding.

---

## 11. Conclusion

FinMate is being developed as a modular accounting automation platform that combines document processing, financial validation, accounting classification, voucher generation, and human approval.

The current prototype establishes the foundation for a more comprehensive system.

Future milestones will focus on persistence, intelligent document understanding, stronger accounting controls, auditability, and advanced automation.

**Project:** FinMate — AI-Powered Accounts Automation System

**Development Status:** Active Development

**Project Type:** University Major Project

**Repository:** https://github.com/SohamDhuri/FinMate