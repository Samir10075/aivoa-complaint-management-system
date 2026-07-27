import ComplaintForm from "./components/ComplaintForm";
import AiCopilotPanel from "./components/AiCopilotPanel";
import "./App.css";

export default function App() {
  return (
    <div className="app-shell">
      <ComplaintForm />
      <AiCopilotPanel />
    </div>
  );
}
