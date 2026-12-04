import { useEffect, useState } from "react";
import InvoiceBooking from "./pages/InvoiceBooking";
import { API_URL } from "./config";


function App() {
  const [currentPage, setCurrentPage] = useState("dashboard");
  const [backendStatus, setBackendStatus] = useState("Checking...");

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((response) => response.json())
      .then((data) => {
        setBackendStatus(data.status);
      })
      .catch(() => {
        setBackendStatus("Backend unavailable");
      });
  }, []);

  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="logo">
          <h1>FinMate</h1>
          <p>Accounts Automation</p>
        </div>

        <nav>
          <button onClick={() => setCurrentPage("dashboard")}>
            Dashboard
          </button>

          <button onClick={() => setCurrentPage("invoice")}>
            Invoice Booking
          </button>

          <button>Reconciliation</button>
          <button>Vendor Payments</button>
          <button>Vendors</button>
          <button>Processing History</button>
        </nav>

        <div className="sidebar-bottom">
          <button>Settings</button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">

        {currentPage === "dashboard" && (
          <>
            <header className="topbar">
              <div>
                <h2>Dashboard</h2>
                <p>Welcome to FinMate</p>
              </div>

              <div className="system-status">
                <span>●</span> Backend {backendStatus}
              </div>
            </header>

            <section>
              <h3>Overview</h3>

              <div className="stats-grid">
                <div className="stat-card">
                  <p>Invoices Processed</p>
                  <h2>0</h2>
                  <span>This month</span>
                </div>

                <div className="stat-card">
                  <p>Pending Approvals</p>
                  <h2>0</h2>
                  <span>Require review</span>
                </div>

                <div className="stat-card">
                  <p>Reconciliation Issues</p>
                  <h2>0</h2>
                  <span>Need verification</span>
                </div>

                <div className="stat-card">
                  <p>Payment Follow-ups</p>
                  <h2>0</h2>
                  <span>Outstanding</span>
                </div>
              </div>
            </section>

            <section>
              <h3>Core Modules</h3>

              <div className="module-grid">

                <div className="module-card">
                  <h3>Invoice Booking</h3>
                  <p>
                    Extract invoice information and generate
                    accounting voucher recommendations.
                  </p>

                  <button onClick={() => setCurrentPage("invoice")}>
                    Open Module →
                  </button>
                </div>

                <div className="module-card">
                  <h3>GST / TDS Reconciliation</h3>
                  <p>
                    Compare financial records and identify
                    discrepancies requiring verification.
                  </p>

                  <button>
                    Open Module →
                  </button>
                </div>

                <div className="module-card">
                  <h3>Vendor Payment Follow-up</h3>
                  <p>
                    Track outstanding payments and prepare
                    AI-generated follow-up emails.
                  </p>

                  <button>
                    Open Module →
                  </button>
                </div>

              </div>
            </section>

            <section>
              <h3>Recent Activity</h3>

              <div className="activity-card">
                <p>No processing activity yet.</p>
                <span>
                  Process your first invoice to see activity here.
                </span>
              </div>
            </section>
          </>
        )}

        {currentPage === "invoice" && (
          <InvoiceBooking />
        )}

      </main>
    </div>
  );
}

export default App;