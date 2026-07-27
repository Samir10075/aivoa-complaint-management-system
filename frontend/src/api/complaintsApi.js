import axios from "axios";

// FastAPI backend base URL. In production you'd read this from an env
// variable (import.meta.env.VITE_API_URL), kept as a plain constant here
// for simplicity during local development.
const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

export async function extractFromText(text) {
  const response = await api.post("/complaints/extract", { text });
  return response.data;
}

export async function extractFromFile(file) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/complaints/extract-file", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}

export async function saveComplaint(fields) {
  const response = await api.post("/complaints", fields);
  return response.data;
}

export async function listComplaints() {
  const response = await api.get("/complaints");
  return response.data;
}

export default api;
