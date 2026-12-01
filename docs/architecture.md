# FinMate — System Architecture

## 1. Introduction

FinMate is an AI-powered accounts automation platform designed to automate invoice processing and accounting voucher preparation.

The system follows a modular frontend-backend architecture. Each backend service is responsible for a specific stage of invoice processing, making the application easier to maintain, test, and extend.

The architecture separates document understanding from accounting validation and approval.

## 2. Architecture Overview

FinMate currently consists of two primary application layers:

1. **Frontend Layer:** React application responsible for user interaction and presentation.
2. **Backend Layer:** FastAPI application responsible for invoice processing, validation, classification, voucher generation, and review management.

### Architecture Diagram

```mermaid
flowchart TB
    U["User"] --> FE["React Frontend<br/>Vite"]
    FE --> API["FastAPI Backend"]

    API --> ROUTER["Invoice API Router"]

    ROUTER --> DP["Document Processor"]
    DP --> IE["Invoice Extractor"]
    IE --> IV["Invoice Validator"]
    IV --> AC["Accounting Classifier"]
    AC --> VG["Voucher Generator"]
    VG --> RM["Review Management"]

    RM --> UI["Pending Review Response"]
    UI --> FE

    FE --> ACTION{"User Decision"}
    ACTION -->|Approve| APPROVE["Approve Endpoint"]
    ACTION -->|Reject| REJECT["Reject Endpoint"]

    APPROVE --> STATUS["Review Status Updated"]
    REJECT --> STATUS
```

## 3. Frontend Architecture

The frontend is developed using React and Vite.

### Responsibilities

- Provide the invoice processing interface.
- Allow users to upload PDF invoices.
- Communicate with the backend through HTTP API requests.
- Display extracted invoice information.
- Display validation results.
- Display accounting classification.
- Display generated debit and credit voucher entries.
- Allow users to approve or reject pending voucher reviews.

### Important Frontend Files

| File | Responsibility |
|---|---|
| `src/App.jsx` | Main application component |
| `src/pages/InvoiceBooking.jsx` | Invoice processing and voucher review interface |
| `src/App.css` | Application-level styling |
| `src/index.css` | Global styling |
| `src/main.jsx` | Frontend entry point |
| `vite.config.js` | Vite development configuration |

## 4. Backend Architecture

The backend is developed using Python and FastAPI.

It follows a modular structure in which API routes coordinate specialized service modules.

### Backend Entry Point

`backend/app/main.py`

Responsibilities:

- Initialize the FastAPI application.
- Register API routers.
- Configure application-level settings and middleware where implemented.

### API Layer

`backend/app/api/invoices.py`

Responsibilities:

- Handle invoice-related API requests.
- Receive uploaded PDF documents.
- Coordinate invoice processing services.
- Return extracted invoice and voucher information.
- Manage approval and rejection requests.

### Service Layer

The service layer contains the core business logic.

#### 4.1 Document Processor

File: `document_processor.py`

Responsible for processing PDF documents and extracting their textual content using PyMuPDF.

#### 4.2 Invoice Extractor

File: `invoice_extractor.py`

Responsible for identifying and extracting structured invoice information, including:

- Vendor details
- GSTIN
- Invoice number
- Invoice date
- Due date
- Taxable value
- CGST
- SGST
- IGST
- Invoice total

#### 4.3 Invoice Validator

File: `invoice_validator.py`

Responsible for checking extracted invoice data and identifying validation issues.

#### 4.4 Accounting Classifier

File: `accounting_classifier.py`

Responsible for determining the appropriate accounting classification for invoice transactions using the currently implemented classification logic.

#### 4.5 Voucher Generator

File: `voucher_generator.py`

Responsible for generating accounting voucher entries using extracted invoice data and classification results.

The voucher generator prepares debit and credit entries and checks whether the voucher balances.

## 5. End-to-End Invoice Processing

The current processing workflow is coordinated by the invoice API.

### Processing Sequence

1. The user selects and uploads a PDF invoice.
2. The frontend sends the document to the backend.
3. The backend processes the PDF.
4. Text is extracted from the document.
5. Structured invoice details are identified.
6. Extracted details are validated.
7. The transaction is classified.
8. Debit and credit voucher entries are generated.
9. A pending review record is created.
10. The backend returns the processing result to the frontend.
11. The user reviews the information and chooses to approve or reject the voucher.

### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend as React Frontend
    participant API as FastAPI
    participant Processor as Document Processor
    participant Extractor as Invoice Extractor
    participant Validator as Invoice Validator
    participant Classifier as Accounting Classifier
    participant Generator as Voucher Generator
    participant Review as Review Management

    User->>Frontend: Upload invoice PDF
    Frontend->>API: POST /api/invoices/process
    API->>Processor: Process PDF
    Processor-->>API: Extracted text
    API->>Extractor: Extract invoice data
    Extractor-->>API: Structured invoice data
    API->>Validator: Validate invoice
    Validator-->>API: Validation results
    API->>Classifier: Classify transaction
    Classifier-->>API: Accounting classification
    API->>Generator: Generate voucher
    Generator-->>API: Debit and credit entries
    API->>Review: Create pending review
    Review-->>API: Review ID and status
    API-->>Frontend: Processing response
    Frontend-->>User: Display invoice and voucher
```

## 6. Accounting Voucher Generation

FinMate uses double-entry accounting principles when generating vouchers.

For an example invoice:

| Account | Debit | Credit |
|---|---:|---:|
| Office Supplies | ₹10,000 | — |
| Input CGST | ₹900 | — |
| Input SGST | ₹900 | — |
| Vendor Payable | — | ₹11,800 |
| **Total** | **₹11,800** | **₹11,800** |

The accounting equation for a balanced voucher is:

**Total Debit = Total Credit**

The system checks voucher balancing before the review can be approved.

## 7. Human-in-the-Loop Approval Architecture

FinMate includes a review workflow to ensure that generated accounting vouchers are not automatically treated as approved transactions.

A review record is created with a unique review ID and an initial pending status.

### Approval Flow

```mermaid
flowchart TD
    A["Voucher Generated"] --> B["Pending Review"]
    B --> C{"User Decision"}
    C -->|Approve| D["Approve API"]
    C -->|Reject| E["Reject API"]
    D --> F["Approved Status"]
    E --> G["Rejected Status"]
```

### Current Review States

| Status | Meaning |
|---|---|
| Pending | Awaiting human review |
| Approved | Approved by the user |
| Rejected | Rejected by the user |

The current implementation stores review records in an in-memory Python dictionary. Persistent storage and a detailed audit trail are planned enhancements.

## 8. API Communication

The frontend communicates with the backend using REST API endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/invoices/upload` | Upload invoice |
| POST | `/api/invoices/extract-text` | Extract PDF text |
| POST | `/api/invoices/extract-data` | Extract invoice information |
| POST | `/api/invoices/generate-voucher` | Generate voucher |
| POST | `/api/invoices/process` | Execute complete invoice processing |
| POST | `/api/invoices/{review_id}/approve` | Approve voucher |
| POST | `/api/invoices/{review_id}/reject` | Reject voucher |

## 9. Data Management

### Current Implementation

- Invoice processing data is handled by backend service functions.
- Pending voucher reviews are stored in an in-memory dictionary.
- Uploaded invoice files are stored locally during processing.
- Review records do not survive backend restarts.

### Planned Architecture Enhancement

SQLite is planned as the first persistent storage layer.

Proposed database entities:

- Invoices
- Voucher Reviews
- Voucher Entries
- Approval and Rejection History

The database will support invoice history, persistent review status, and future audit functionality.

## 10. Security and Reliability Considerations

The following improvements are relevant to future development:

- Validate uploaded file types and sizes.
- Protect API endpoints against unauthorized approval requests.
- Store sensitive configuration in environment variables.
- Avoid committing invoice documents or credentials to public repositories.
- Enforce accounting validation on the backend.
- Maintain a persistent approval audit trail.
- Handle malformed PDFs and extraction failures safely.

## 11. Future Architecture Enhancements

Planned architectural improvements include:

1. SQLite database integration.
2. LLM-assisted invoice understanding.
3. Improved accounting classification.
4. Stronger GST and TDS validation.
5. Duplicate invoice detection.
6. Persistent invoice history.
7. Approval audit logging.
8. Role-based access control.
9. Accounting software integrations.
10. Vendor payment follow-up automation.

## 12. Architecture Design Principle

FinMate is designed around the separation of responsibilities:

- Document processing understands the invoice.
- Extraction converts document content into structured information.
- Validation checks financial consistency.
- Classification identifies the accounting category.
- Voucher generation applies accounting logic.
- Human review provides final approval.

This separation supports a reliable, modular, and extensible accounting automation platform.

---

**Project:** FinMate — AI-Powered Accounts Automation System  
**Architecture Status:** Initial Implementation  
**Documentation:** Living document, updated as the system evolves.