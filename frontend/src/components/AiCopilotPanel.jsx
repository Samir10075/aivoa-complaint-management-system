import { useState, useRef } from "react";
import { useDispatch, useSelector } from "react-redux";
import {
  extractionStarted,
  extractionFailed,
  fieldsPopulated,
} from "../store/complaintSlice";
import { extractFromText, extractFromFile } from "../api/complaintsApi";

const WELCOME_MESSAGE = {
  role: "assistant",
  text: "Ready to process new complaints. You can paste the raw email from the customer, or upload a PDF of the complaint report. I will extract the data and run the initial risk assessment.",
};

export default function AiCopilotPanel() {
  const dispatch = useDispatch();
  const status = useSelector((state) => state.complaint.status);
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [input, setInput] = useState("");
  const fileInputRef = useRef(null);

  function addMessage(role, text) {
    setMessages((prev) => [...prev, { role, text }]);
  }

  async function runExtraction(sourceLabel, extractFn) {
    dispatch(extractionStarted());
    try {
      const fields = await extractFn();
      dispatch(fieldsPopulated(fields));
      addMessage(
        "assistant",
        `Complaint parsed successfully from ${sourceLabel}. I've extracted the product details, mapped the batch information, and generated an initial risk assessment. The form on the left is now populated — review and edit any field before saving.`
      );
    } catch (err) {
      const message = err.response?.data?.detail || err.message;
      dispatch(extractionFailed(message));
      addMessage("assistant", `Something went wrong during extraction: ${message}`);
    }
  }

  async function handleSend() {
    const text = input.trim();
    if (!text) return;
    addMessage("user", text);
    setInput("");
    await runExtraction("your message", () => extractFromText(text));
  }

  async function handleFileChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    addMessage("user", `📄 ${file.name}`);
    await runExtraction(file.name, () => extractFromFile(file));
    e.target.value = ""; // allow re-uploading the same file later
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="panel copilot-panel">
      <div className="panel-header">
        <div>
          <h2>AI Complaint Intake Assistant</h2>
          <p className="subtitle">Powered by LangGraph + Groq</p>
        </div>
        <span className="beta-badge">BETA</span>
      </div>

      <div className="upload-zone">
        <input
          type="file"
          accept=".pdf,.txt,.eml"
          ref={fileInputRef}
          onChange={handleFileChange}
          style={{ display: "none" }}
        />
        <button
          className="upload-btn"
          onClick={() => fileInputRef.current?.click()}
        >
          📎 Drag &amp; drop complaint document here, or click to browse
        </button>
        <p className="upload-hint">Supported formats: PDF, TXT, EML. Max size: 10MB</p>
      </div>

      <div className="chat-log">
        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble chat-${m.role}`}>
            {m.text}
          </div>
        ))}
        {status === "extracting" && (
          <div className="chat-bubble chat-assistant chat-loading">
            Analyzing document content and extracting key details...
          </div>
        )}
      </div>

      <div className="chat-input-row">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Paste a complaint email or ask about this complaint..."
        />
        <button className="btn btn-primary" onClick={handleSend}>
          Send
        </button>
      </div>
      <p className="disclaimer">AI responses may contain errors. Please verify information.</p>
    </div>
  );
}
