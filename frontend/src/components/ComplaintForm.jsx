import { useDispatch, useSelector } from "react-redux";
import { fieldChanged, formReset, saveStarted, saveSucceeded, saveFailed } from "../store/complaintSlice";
import { saveComplaint } from "../api/complaintsApi";

// Field groups mirror the 4 sections in the reference UI screenshot exactly:
// 1. Origin & customer  2. Product & batch  3. Complaint details  4. Assessment & priority
const FIELD_GROUPS = [
  {
    title: "1. Origin & Customer Details",
    fields: [
      { name: "complaint_source", label: "Complaint Source" },
      { name: "customer_name", label: "Customer Name" },
    ],
  },
  {
    title: "2. Product & Batch Identification",
    fields: [
      { name: "product_name", label: "Product Name" },
      { name: "product_strength", label: "Product Strength" },
      { name: "batch_lot_number", label: "Batch / Lot Number" },
      { name: "manufacturing_date", label: "Manufacturing Date" },
      { name: "expiry_date", label: "Expiry Date" },
      { name: "quantity_affected", label: "Quantity Affected" },
    ],
  },
  {
    title: "3. Complaint Details",
    fields: [
      { name: "complaint_type", label: "Complaint Type" },
      { name: "complaint_date", label: "Complaint Date" },
      { name: "complaint_description", label: "Complaint Description", textarea: true },
    ],
  },
  {
    title: "4. Initial Assessment & Priority",
    fields: [
      { name: "initial_severity", label: "Initial Severity" },
      { name: "priority", label: "Priority" },
      { name: "suggested_next_action", label: "Suggested Next Action", textarea: true },
      { name: "initial_risk_assessment", label: "Initial Risk Assessment", textarea: true },
    ],
  },
];

export default function ComplaintForm() {
  const dispatch = useDispatch();
  const fields = useSelector((state) => state.complaint.fields);
  const status = useSelector((state) => state.complaint.status);

  function handleChange(name, value) {
    dispatch(fieldChanged({ name, value }));
  }

  async function handleSave() {
    dispatch(saveStarted());
    try {
      await saveComplaint(fields);
      dispatch(saveSucceeded());
    } catch (err) {
      const message = err.response?.data?.detail || err.message;
      dispatch(saveFailed(message));
    }
  }

  function handleReset() {
    dispatch(formReset());
  }

  return (
    <div className="panel form-panel">
      <div className="panel-header">
        <div>
          <h2>Log Customer Complaint</h2>
          <p className="subtitle">API &amp; FDF Quality Assurance Module</p>
        </div>
        <span className={`status-badge status-${status}`}>
          {status === "ready" && "Ready to Commit"}
          {status === "extracting" && "Pending Triage"}
          {status === "saved" && "Saved"}
          {status === "saving" && "Saving..."}
          {status === "idle" && "Pending Triage"}
          {status === "error" && "Error"}
        </span>
      </div>

      <div className="form-body">
        {FIELD_GROUPS.map((group) => (
          <div className="field-group" key={group.title}>
            <h3>{group.title}</h3>
            <div className="field-grid">
              {group.fields.map((f) => (
                <label
                  key={f.name}
                  className={f.textarea ? "field full-width" : "field"}
                >
                  <span className="field-label">{f.label}</span>
                  {f.textarea ? (
                    <textarea
                      value={fields[f.name] || ""}
                      placeholder="Awaiting AI extraction..."
                      onChange={(e) => handleChange(f.name, e.target.value)}
                      rows={3}
                    />
                  ) : (
                    <input
                      type="text"
                      value={fields[f.name] || ""}
                      placeholder="Awaiting AI extraction..."
                      onChange={(e) => handleChange(f.name, e.target.value)}
                    />
                  )}
                </label>
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="form-actions">
        <button className="btn btn-secondary" onClick={handleReset}>
          Reset Form
        </button>
        <button
          className="btn btn-primary"
          onClick={handleSave}
          disabled={status === "saving"}
        >
          {status === "saving" ? "Saving..." : "Save Complaint"}
        </button>
      </div>
    </div>
  );
}
