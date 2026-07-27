import { createSlice } from "@reduxjs/toolkit";

// Every field on the 'Log Customer Complaint' form. Mirrors ComplaintFields
// on the backend exactly, so extraction results can be dropped straight in.
const emptyComplaint = {
  complaint_source: "",
  customer_name: "",
  product_name: "",
  product_strength: "",
  batch_lot_number: "",
  manufacturing_date: "",
  expiry_date: "",
  quantity_affected: "",
  complaint_type: "",
  complaint_date: "",
  complaint_description: "",
  initial_severity: "",
  priority: "",
  suggested_next_action: "",
  initial_risk_assessment: "",
};

const complaintSlice = createSlice({
  name: "complaint",
  initialState: {
    fields: emptyComplaint,
    status: "idle", // idle | extracting | ready | saving | saved | error
    errorMessage: null,
  },
  reducers: {
    // Called field-by-field when the user types directly into the form.
    fieldChanged(state, action) {
      const { name, value } = action.payload;
      state.fields[name] = value;
    },
    // Called once when the AI extraction result comes back — auto-fills
    // every field on the form in one shot, exactly like the demo video.
    fieldsPopulated(state, action) {
      state.fields = { ...state.fields, ...action.payload };
      state.status = "ready";
    },
    extractionStarted(state) {
      state.status = "extracting";
      state.errorMessage = null;
    },
    extractionFailed(state, action) {
      state.status = "error";
      state.errorMessage = action.payload;
    },
    saveStarted(state) {
      state.status = "saving";
    },
    saveSucceeded(state) {
      state.status = "saved";
    },
    saveFailed(state, action) {
      state.status = "error";
      state.errorMessage = action.payload;
    },
    formReset(state) {
      state.fields = emptyComplaint;
      state.status = "idle";
      state.errorMessage = null;
    },
  },
});

export const {
  fieldChanged,
  fieldsPopulated,
  extractionStarted,
  extractionFailed,
  saveStarted,
  saveSucceeded,
  saveFailed,
  formReset,
} = complaintSlice.actions;

export default complaintSlice.reducer;
