# FinMate — AI-Powered Accounts Automation System

**An intelligent invoice processing and accounting automation platform with human-in-the-loop approval.**

---

## 1. Project Overview

FinMate is an AI-powered accounts automation system designed to simplify invoice processing and reduce repetitive manual accounting work.

The system accepts invoice documents in PDF format, extracts relevant financial information, validates invoice data, classifies accounting transactions, and generates corresponding accounting vouchers.

It also includes a human review and approval workflow, allowing users to inspect generated vouchers before approving or rejecting them.

FinMate follows a central design principle:

> **Let the AI understand the transaction; let the accounting engine enforce the rules.**

The goal is to combine intelligent document processing with structured accounting logic and human oversight.

## 2. Problem Statement

Traditional invoice processing often involves repetitive manual activities:

- Reading invoice documents and extracting information.
- Entering vendor and invoice details manually.
- Identifying taxable amounts and applicable GST components.
- Determining appropriate accounting classifications.
- Preparing debit and credit voucher entries.
- Checking whether accounting entries are balanced.
- Reviewing and approving accounting transactions.

These activities can consume significant time and introduce human errors.

FinMate aims to automate these steps through document processing, financial data validation, accounting classification, voucher generation, and a controlled approval workflow.

## 3. Project Objectives

The primary objectives are:

1. Automate invoice document processing.
2. Extract structured financial information from PDF invoices.
3. Validate extracted invoice details.
4. Classify invoice transactions into appropriate accounting categories.
5. Generate balanced accounting vouchers.
6. Provide a human-in-the-loop review and approval process.
7. Build a modular architecture that can support future AI and accounting integrations.

## 4. Current Features

The following functionality is implemented in the current project:

| Feature | Description | Status |
|---|---|---|
| PDF invoice upload | Upload invoice documents through the application | Implemented |
| Text extraction | Extract text from PDF invoices | Implemented |
| Invoice data extraction | Identify invoice fields and financial details | Implemented |
| Invoice validation | Validate extracted invoice information | Implemented |
| Accounting classification | Classify invoice transactions | Implemented |
| Voucher generation | Generate debit and credit accounting entries | Implemented |
| Voucher balancing | Check debit and credit totals | Implemented |
| Review workflow | Create pending voucher review records | Implemented |
| Approval workflow | Approve pending voucher reviews | Implemented |
| Rejection workflow | Reject pending voucher reviews with a reason | Implemented |

**Important:** The current implementation uses rule-based processing and classification. Integration with an external LLM or AI provider has not yet been completed.

## 5. Technology Stack

### Frontend
- React
- Vite
- JavaScript
- HTML and CSS

### Backend
- Python
- FastAPI
- Uvicorn

### Document Processing
- PyMuPDF for PDF text extraction

### Development Tools
- Antigravity IDE
- Git
- GitHub
- Node.js and npm
- Python virtual environment

## 6. System Architecture

FinMate follows a frontend-backend architecture.

- The React frontend provides the user interface for invoice processing and voucher review.
- The FastAPI backend exposes REST API endpoints.
- Backend services handle document processing, extraction, validation, classification, and voucher generation.
- The review workflow maintains pending, approved, and rejected voucher states.

### High-Level Processing Workflow

```text
                USER
                  |
                  v
          REACT FRONTEND
                  |
                  v
          FASTAPI BACKEND
                  |
                  v
           PDF INVOICE UPLOAD
                  |
                  v
          DOCUMENT PROCESSING
                  |
                  v
           TEXT EXTRACTION
                  |
                  v
          INVOICE DATA EXTRACTION
                  |
                  v
           INVOICE VALIDATION
                  |
                  v
       ACCOUNTING CLASSIFICATION
                  |
                  v
           VOUCHER GENERATION
                  |
                  v
          HUMAN REVIEW PROCESS
                  |
             +----+----+
             |         |
             v         v
          APPROVE    REJECT
             |         |
             v         v
        APPROVED    REJECTED
```

For more architectural details, see [`docs/architecture.md`](docs/architecture.md) (planned).

## 7. Invoice Processing Workflow

The current invoice processing workflow is handled through the backend processing endpoint.

### Step 1: Invoice Upload
The user uploads a PDF invoice through the frontend.

### Step 2: Document Processing
The backend processes the uploaded PDF and extracts its textual content using PyMuPDF.

### Step 3: Invoice Data Extraction
The extraction service identifies relevant invoice information, such as:

- Vendor name
- Vendor GSTIN
- Invoice number
- Invoice date
- Due date
- Taxable amount
- CGST
- SGST
- IGST
- Invoice total

### Step 4: Invoice Validation
The extracted invoice information is passed through validation checks.

### Step 5: Accounting Classification
The accounting classification service determines the appropriate accounting category for the transaction.

### Step 6: Voucher Generation
The voucher generation service prepares debit and credit entries based on the extracted and classified invoice information.

### Step 7: Human Review
A pending review record is created. The frontend displays the invoice details, validation results, classification, and generated voucher.

### Step 8: Approval or Rejection
The user can approve or reject the pending review.

The current review records are stored in application memory. They are not yet persisted in a database.

## 8. Backend API Endpoints

The backend currently exposes the following invoice-related endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/invoices/upload` | Upload an invoice PDF |
| POST | `/api/invoices/extract-text` | Extract text from a PDF |
| POST | `/api/invoices/extract-data` | Extract structured invoice information |
| POST | `/api/invoices/generate-voucher` | Generate accounting voucher entries |
| POST | `/api/invoices/process` | Run the complete invoice processing workflow |
| POST | `/api/invoices/{review_id}/approve` | Approve a pending voucher review |
| POST | `/api/invoices/{review_id}/reject` | Reject a pending voucher review |

Interactive API documentation is available through FastAPI Swagger UI.

## 9. Project Structure

```text
FinMate/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── invoices.py
│   │   │
│   │   ├── services/
│   │   │   ├── accounting_classifier.py
│   │   │   ├── document_processor.py
│   │   │   ├── invoice_extractor.py
│   │   │   ├── invoice_validator.py
│   │   │   └── voucher_generator.py
│   │   │
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── uploads/             # Local uploaded files; excluded from Git
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── pages/
│   │   │   └── InvoiceBooking.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
├── docs/                    # Project documentation (to be added)
├── .gitignore
└── README.md
```

## 10. Installation and Setup

### Prerequisites

Install the following:

- Python 3
- Node.js and npm
- Git

### Clone the Repository

```bash
git clone https://github.com/SohamDhuri/FinMate.git
cd FinMate
```

### Backend Setup

Open a terminal and navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI development server:

```bash
uvicorn app.main:app --reload
```

Backend address:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

Frontend address:

```text
http://localhost:5173
```

Keep both frontend and backend development servers running while using the application.

## 11. Current Implementation Limitations

FinMate is under active development. The following limitations are known:

- Invoice processing currently relies on PDF text extraction and implemented extraction logic.
- External LLM integration has not yet been implemented.
- Accounting classification currently uses rule-based logic.
- Voucher review records are stored in an in-memory Python dictionary.
- Review records are lost when the backend restarts.
- Persistent database storage has not yet been implemented.
- A complete approval audit trail is not yet available.
- GST and TDS reconciliation features are not yet implemented.
- Vendor payment follow-up automation is not yet implemented.
- Further backend-side enforcement of approval validation requirements is needed.

## 12. Future Development Roadmap

Planned improvements include:

1. **Database Integration**
   - Introduce SQLite for persistent invoice and voucher review storage.
   - Preserve approval and rejection states across application restarts.

2. **AI and LLM Integration**
   - Integrate an LLM for more flexible invoice understanding and extraction.
   - Improve accounting classification while retaining deterministic accounting checks.

3. **Accounting Validation**
   - Strengthen GST and TDS validation.
   - Improve invoice consistency and duplicate detection.
   - Enforce validation rules independently on the backend before approval.

4. **Invoice History**
   - Build an invoice history dashboard.
   - Support filtering by vendor, date, and review status.

5. **Approval and Audit Trail**
   - Maintain a record of approval and rejection actions.
   - Track review timestamps and rejection reasons.

6. **Advanced Automation**
   - Explore vendor payment follow-ups.
   - Explore accounting software integrations.
   - Improve reporting and analytics.

## 13. Development Philosophy

FinMate is being developed around three principles:

- **Intelligence:** Automate document understanding and transaction classification.
- **Accuracy:** Enforce accounting rules and financial validation.
- **Accountability:** Keep humans involved in reviewing and approving accounting transactions.

The objective is not simply to automate data entry, but to build a reliable and extensible accounting automation workflow.

## 14. Repository

GitHub: https://github.com/SohamDhuri/FinMate

---

**Project:** FinMate — AI-Powered Accounts Automation System  
**Development Status:** Active Development  
**Project Type:** University Major Project