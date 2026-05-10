import React, { useMemo, useState } from "react";
import TimesheetPage from "./pages/TimesheetPage";
import AuditPage from "./pages/AuditPage";

const menuItems = [
  "Timesheet",
  "Leave",
  "iEvolve",
  "Travel",
  "IT Helpdesk",
  "Audit Log",
];

function App() {
  const [activeTab, setActiveTab] = useState("Timesheet");

  const content = useMemo(() => {
    if (activeTab === "Timesheet") {
      return <TimesheetPage />;
    }

    if (activeTab === "Audit Log") {
      return <AuditPage />;
    }

    return <div className="coming-soon">Coming soon</div>;
  }, [activeTab]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">Ultimatix</div>
        {menuItems.map((item) => (
          <button
            key={item}
            className={`menu-item ${activeTab === item ? "active" : ""}`}
            onClick={() => setActiveTab(item)}
            type="button"
          >
            {item}
          </button>
        ))}
      </aside>

      <main className="main-panel">
        <header className="main-header">Ultimatix Reimagined</header>
        <section className="page-wrap">{content}</section>
      </main>
    </div>
  );
}

export default App;
