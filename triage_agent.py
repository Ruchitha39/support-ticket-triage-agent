# triage/triage_agent.py
import os
import json
import re
from typing import List, Dict, Any, Optional, Tuple
import requests
from pydantic import BaseModel
from dotenv import load_dotenv

# Load .env (if present)
load_dotenv()

# Debug env load
print(" DEBUG: OPENROUTER_API_KEY loaded? =>", os.getenv("OPENROUTER_API_KEY") is not None)
print(" DEBUG: OPENROUTER_MODEL =>", os.getenv("OPENROUTER_MODEL"))

# KB
KB_PATH = os.path.join(os.path.dirname(__file__), "kb.json")

class KBEntry(BaseModel):
    id: str
    title: str
    tags: List[str]
    summary: str
    resolution: str
    keywords: List[str]

with open(KB_PATH, 'r', encoding='utf-8') as f:
    RAW_KB = json.load(f)
KB: List[KBEntry] = [KBEntry(**e) for e in RAW_KB]

# Simple KB search utilities
def normalize(text: str) -> List[str]:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return [t for t in text.split() if len(t) > 1]

def score_kb_entry(query: str, entry: KBEntry) -> float:
    qtokens = set(normalize(query))
    kws = set([k.lower() for k in entry.keywords + entry.tags + [entry.title]])
    return len(qtokens & kws)

def search_kb(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    scored = [(e, score_kb_entry(query, e)) for e in KB]
    scored.sort(key=lambda x: x[1], reverse=True)
    return [
        {
            "id": e.id,
            "title": e.title,
            "summary": e.summary,
            "resolution": e.resolution,
            "score": s,
        }
        for e, s in scored[:top_k]
    ]

# OpenRouter / LLM config
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# If you want to override via env var, set OPENROUTER_MODEL; else use recommended default
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL") or "openai/gpt-oss-20b:free"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def call_openrouter(prompt: str) -> Optional[str]:
    """Call OpenRouter and return the assistant content text; return None on failure."""
    if not OPENROUTER_API_KEY:
        print(" DEBUG: No API key found — using fallback classifier")
        return None

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": "You are a concise support-triage assistant. Return only JSON when asked."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.0,
        "max_tokens": 400
    }

    try:
        resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        # Debug: print raw response so we can inspect unexpected formatting
        print(" DEBUG RAW LLM RESPONSE:")
        print(json.dumps(data, indent=2))
        # Extract content
        content = data["choices"][0]["message"]["content"]
        return content
    except Exception as e:
        print(" DEBUG: LLM request failed:", e)
        return None

# Simple heuristic classifier (fallback)
CATEGORY_CANDIDATES = ["Billing", "Login", "Performance", "Bug", "Question/How-To", "Security", "Other"]
SEVERITY_CANDIDATES = ["Low", "Medium", "High", "Critical"]

def simple_classifier(description: str) -> Dict[str, str]:
    d = description.lower()
    if any(w in d for w in ["invoice", "billing", "charge", "refund"]):
        cat = "Billing"
    elif any(w in d for w in ["login", "signin", "password", "sso", "auth"]):
        cat = "Login"
    elif any(w in d for w in ["slow", "latency", "performance", "timeout"]):
        cat = "Performance"
    elif any(w in d for w in ["error", "exception", "stack", "500", "fail", "bug"]):
        cat = "Bug"
    elif any(w in d for w in ["how", "help", "question"]):
        cat = "Question/How-To"
    else:
        cat = "Other"

    if any(w in d for w in ["data loss", "security", "critical", "down", "500"]):
        sev = "Critical"
    elif any(w in d for w in ["unable", "can't", "cannot", "fail", "500"]):
        sev = "High"
    elif any(w in d for w in ["slow", "delay", "error"]):
        sev = "Medium"
    else:
        sev = "Low"

    return {"category": cat, "severity": sev}

# Robust LLM classification with JSON extraction
def classify_ticket_with_llm(description: str) -> Dict[str, str]:
    prompt = (
        "Extract a JSON object with keys: summary, category, severity.\n"
        "Return only valid JSON, nothing else.\n"
        "summary: 1-2 short lines\n"
        f"categories: {', '.join(CATEGORY_CANDIDATES)}\n"
        f"severities: {', '.join(SEVERITY_CANDIDATES)}\n\n"
        f"Ticket description:\n\"\"\"{description}\"\"\"\n\n"
        "Example output:\n"
        '{"summary":"...","category":"Bug","severity":"High"}'
    )

    text = call_openrouter(prompt)
    if not text:
        # fallback
        sc = simple_classifier(description)
        return {"summary": description.strip().split("\n")[0], "category": sc["category"], "severity": sc["severity"]}

    # Try parsing JSON directly or extracting JSON substring
    try:
        return json.loads(text)
    except Exception:
        pass

    try:
        m = re.search(r"\{.*\}", text, re.DOTALL)
        if m:
            return json.loads(m.group(0))
    except Exception:
        pass

    # final fallback
    sc = simple_classifier(description)
    return {"summary": description.strip().split("\n")[0], "category": sc["category"], "severity": sc["severity"]}

# Orchestration: triage()
def triage(description: str) -> Dict[str, Any]:
    description = (description or "").strip()
    if not description:
        return {"error": "empty_description", "message": "Description is empty. Please provide a ticket description."}

    classified = classify_ticket_with_llm(description)
    summary = classified.get("summary") or description[:200]
    category = classified.get("category")
    severity = classified.get("severity")

    kb_results = search_kb(description, top_k=3)
    top_score = kb_results[0]["score"] if kb_results else 0
    is_known = top_score > 0

    if is_known:
        if severity in ("High", "Critical"):
            next_action = "Attach KB article and escalate to backend team"
        else:
            next_action = "Attach this KB article and respond to user"
    else:
        if severity in ("High", "Critical"):
            next_action = "Escalate to backend team"
        else:
            next_action = "Ask customer for more logs / screenshots"

    return {
        "summary": summary,
        "category": category,
        "severity": severity,
        "kb_matches": kb_results,
        "classification": "known_issue" if is_known else "new_issue",
        "next_action": next_action,
    }
