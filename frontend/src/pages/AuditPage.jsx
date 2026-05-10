import React, { useEffect, useState } from "react";

const API_BASE = "http://localhost:8000";

function AuditPage() {
  const [entries, setEntries] = useState([]);

  useEffect(() => {
    let mounted = true;

    const fetchAudit = async () => {
      try {
        const response = await fetch(`${API_BASE}/api/audit`);
        if (!response.ok) {
          return;
        }

        const data = await response.json();
        if (mounted) {
          setEntries(data.entries || []);
        }
      } catch (error) {
        // Keep demo minimal: silent failure with retained data
      }
    };

    fetchAudit();
    const intervalId = setInterval(fetchAudit, 10000);

    return () => {
      mounted = false;
      clearInterval(intervalId);
    };
  }, []);

  return (
    <div className="card">
      <h2>Manager Audit Dashboard</h2>
      <p className="subtitle">Every AI action is logged and traceable</p>

      <div className="table-wrap">
        <table className="timesheet-table">
          <thead>
            <tr>
              <th>Employee</th>
              <th>Module</th>
              <th>Action</th>
              <th>Timestamp</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {entries.length === 0 ? (
              <tr>
                <td colSpan="5">No audit entries yet</td>
              </tr>
            ) : (
              entries.map((entry, index) => (
                <tr key={`${entry.timestamp}-${index}`}>
                  <td>{entry.emp_id || "-"}</td>
                  <td>{entry.module || "-"}</td>
                  <td>{entry.action || "-"}</td>
                  <td>{entry.timestamp ? new Date(entry.timestamp).toLocaleString() : "-"}</td>
                  <td>
                    <span className={`status-pill ${entry.status === "success" ? "ok" : "bad"}`}>
                      {entry.status || "unknown"}
                    </span>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default AuditPage;
