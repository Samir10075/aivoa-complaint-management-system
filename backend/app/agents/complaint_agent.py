import json
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

from app.services.groq_client import get_groq_client, EXTRACTION_MODEL, REASONING_MODEL
from app.agents.prompts import EXTRACTION_SYSTEM_PROMPT, RISK_ASSESSMENT_SYSTEM_PROMPT


class ComplaintAgentState(TypedDict):
    """
    The shared state object that flows through the graph.
    Each node reads from it and writes back into it — this is the core
    LangGraph idea: a graph of steps that all operate on one shared state.
    """
    raw_text: str
    extracted_fields: Optional[dict]
    risk_fields: Optional[dict]
    error: Optional[str]


def _call_groq_json(model: str, system_prompt: str, user_text: str) -> dict:
    """Helper: calls Groq chat completion and parses the JSON response.
    Groq/OpenAI-style clients support response_format={"type": "json_object"}
    to strongly bias the model toward valid JSON output."""
    client = get_groq_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text},
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content
    return json.loads(content)


# ---- Node 1: extract structured fields from raw complaint text ----
def extract_fields_node(state: ComplaintAgentState) -> ComplaintAgentState:
    try:
        fields = _call_groq_json(
            EXTRACTION_MODEL, EXTRACTION_SYSTEM_PROMPT, state["raw_text"]
        )
        state["extracted_fields"] = fields
    except Exception as e:
        state["error"] = f"extraction_failed: {e}"
    return state


# ---- Node 2: assess risk/severity/priority based on extracted fields ----
def risk_assessment_node(state: ComplaintAgentState) -> ComplaintAgentState:
    if state.get("error"):
        return state  # skip if extraction already failed
    try:
        fields_json = json.dumps(state["extracted_fields"])
        risk = _call_groq_json(
            REASONING_MODEL, RISK_ASSESSMENT_SYSTEM_PROMPT, fields_json
        )
        state["risk_fields"] = risk
    except Exception as e:
        state["error"] = f"risk_assessment_failed: {e}"
    return state


def build_complaint_graph():
    """
    Builds the LangGraph workflow:

        extract_fields  -->  assess_risk  -->  END

    This mirrors the demo video's flow: paste/upload complaint -> AI extracts
    fields into the form -> AI also produces the risk assessment panel.
    """
    graph = StateGraph(ComplaintAgentState)
    graph.add_node("extract_fields", extract_fields_node)
    graph.add_node("assess_risk", risk_assessment_node)

    graph.set_entry_point("extract_fields")
    graph.add_edge("extract_fields", "assess_risk")
    graph.add_edge("assess_risk", END)

    return graph.compile()


# Compiled once at import time, reused across requests.
complaint_graph = build_complaint_graph()


def run_complaint_extraction(raw_text: str) -> dict:
    """Entry point called by the API layer. Runs the graph and returns a
    single merged dict matching ComplaintFields, ready to send to the frontend."""
    initial_state: ComplaintAgentState = {
        "raw_text": raw_text,
        "extracted_fields": None,
        "risk_fields": None,
        "error": None,
    }
    result = complaint_graph.invoke(initial_state)

    if result.get("error"):
        raise RuntimeError(result["error"])

    merged = {**(result["extracted_fields"] or {}), **(result["risk_fields"] or {})}
    return merged
