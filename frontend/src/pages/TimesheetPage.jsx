import React, { useMemo, useState } from "react";

const API_BASE = "http://localhost:8000";

const initialForm = {
  project: "",
  hours_mon: "",
  hours_tue: "",
  hours_wed: "",
  hours_thu: "",
  hours_fri: "",
  task_type: "",
  notes: "",
};

const fieldOrder = [
  "project",
  "hours_mon",
  "hours_tue",
  "hours_wed",
  "hours_thu",
  "hours_fri",
  "task_type",
  "notes",
];

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function TimesheetPage() {
  const [form, setForm] = useState(initialForm);
  const [filling, setFilling] = useState(false);
  const [filledFields, setFilledFields] = useState([]);
  const [smartDone, setSmartDone] = useState(false);
  const [canSubmit, setCanSubmit] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [toast, setToast] = useState("");

  const total = useMemo(() => {
    const values = [
      form.hours_mon,
      form.hours_tue,
      form.hours_wed,
      form.hours_thu,
      form.hours_fri,
    ];
    return values.reduce((sum, value) => sum + (Number(value) || 0), 0);
  }, [form]);

  const showValue = (value) => (value === "" ? "—" : value);

  const fillSequentially = async (data) => {
    setFilledFields([]);
    for (const key of fieldOrder) {
      if (data[key] !== undefined) {
        setForm((prev) => ({ ...prev, [key]: data[key] }));
        setFilledFields((prev) => [...prev, key]);
        await wait(200);
      }
    }
  };

  const handleRepeatLastWeek = () => {
    const hardcoded = {
      project: "Project Apollo",
      hours_mon: 8,
      hours_tue: 8,
      hours_wed: 8,
      hours_thu: 8,
      hours_fri: 8,
      task_type: "Development",
      notes: "Sprint 14 delivery",
    };

    setForm(hardcoded);
    setFilledFields([]);
    setSmartDone(false);
    setCanSubmit(true);
  };

  const handleFieldChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    setCanSubmit(true);
  };

  const handleSmartFill = async () => {
    setToast("");
    setFilling(true);
    setSmartDone(false);
    setCanSubmit(false);

    try {
      const response = await fetch(`${API_BASE}/api/smart-fill`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ module: "timesheet", emp_id: "EMP001" }),
      });

      if (!response.ok) {
        throw new Error("Smart fill failed");
      }

      const data = await response.json();
      await fillSequentially(data);
      setSmartDone(true);
      setCanSubmit(true);
    } catch (error) {
      setToast("Smart Fill failed. Check backend, Ollama, and MongoDB settings.");
    } finally {
      setFilling(false);
    }
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    setToast("");

    try {
      const response = await fetch(`${API_BASE}/api/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ emp_id: "EMP001", data: form }),
      });

      if (!response.ok) {
        throw new Error("Submit failed");
      }

      const result = await response.json();
      setToast(`✅ Timesheet submitted! Ref: ${result.ref}`);
    } catch (error) {
      setToast("Submit failed. Please retry.");
    } finally {
      setSubmitting(false);
    }
  };

  const isFilled = (field) => filledFields.includes(field);

  return (
    <div className="card">
      <h2>Weekly Timesheet — Rahul Sharma — Week 19, 2026</h2>

      <div className="table-wrap">
        <table className="timesheet-table">
          <thead>
            <tr>
              <th>Project</th>
              <th>Mon</th>
              <th>Tue</th>
              <th>Wed</th>
              <th>Thu</th>
              <th>Fri</th>
              <th>Total</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td className={isFilled("project") ? "filled" : ""}>
                <input
                  type="text"
                  value={form.project}
                  onChange={(e) => handleFieldChange("project", e.target.value)}
                  placeholder="Enter project"
                />
              </td>
              <td className={isFilled("hours_mon") ? "filled" : ""}>
                <input
                  type="number"
                  value={form.hours_mon}
                  onChange={(e) => handleFieldChange("hours_mon", Number(e.target.value) || "")}
                  placeholder="0"
                />
              </td>
              <td className={isFilled("hours_tue") ? "filled" : ""}>
                <input
                  type="number"
                  value={form.hours_tue}
                  onChange={(e) => handleFieldChange("hours_tue", Number(e.target.value) || "")}
                  placeholder="0"
                />
              </td>
              <td className={isFilled("hours_wed") ? "filled" : ""}>
                <input
                  type="number"
                  value={form.hours_wed}
                  onChange={(e) => handleFieldChange("hours_wed", Number(e.target.value) || "")}
                  placeholder="0"
                />
              </td>
              <td className={isFilled("hours_thu") ? "filled" : ""}>
                <input
                  type="number"
                  value={form.hours_thu}
                  onChange={(e) => handleFieldChange("hours_thu", Number(e.target.value) || "")}
                  placeholder="0"
                />
              </td>
              <td className={isFilled("hours_fri") ? "filled" : ""}>
                <input
                  type="number"
                  value={form.hours_fri}
                  onChange={(e) => handleFieldChange("hours_fri", Number(e.target.value) || "")}
                  placeholder="0"
                />
              </td>
              <td>{total === 0 ? "—" : total}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div className="meta-grid">
        <div>
          <label>Task Type</label>
          <input
            type="text"
            value={form.task_type}
            onChange={(e) => handleFieldChange("task_type", e.target.value)}
            placeholder="e.g., Development"
            className={`meta-input ${isFilled("task_type") ? "filled" : ""}`}
          />
        </div>
        <div>
          <label>Notes</label>
          <textarea
            value={form.notes}
            onChange={(e) => handleFieldChange("notes", e.target.value)}
            placeholder="Add notes here"
            className={`meta-input ${isFilled("notes") ? "filled" : ""}`}
            rows="3"
          />
        </div>
      </div>

      <div className="action-row">
        <button className="btn btn-outline" type="button" onClick={handleRepeatLastWeek}>
          🔁 Repeat Last Week
        </button>

        <button className={`btn btn-primary ${smartDone ? "success" : ""}`} type="button" onClick={handleSmartFill} disabled={filling}>
          {filling ? (
            <>
              <span className="spinner" /> AI thinking...
            </>
          ) : smartDone ? (
            "✓ Fields filled"
          ) : (
            "✨ Smart Fill"
          )}
        </button>

        <button className="btn btn-submit" type="button" onClick={handleSubmit} disabled={submitting}>
          {submitting ? "Submitting..." : "Confirm & Submit"}
        </button>
      </div>

      {toast ? <div className="toast">{toast}</div> : null}
    </div>
  );
}

export default TimesheetPage;
