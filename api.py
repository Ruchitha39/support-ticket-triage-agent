# api.py
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from triage.triage_agent import triage, OPENROUTER_API_KEY, OPENROUTER_MODEL

app = FastAPI(title="Support Ticket Triage Agent")

# allow local testing from Streamlit (development only)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["*"],
)

class TriageRequest(BaseModel):
    description: str

@app.on_event("startup")
def startup_event():
    print(" Triage API starting up")
    print(" OPENROUTER_API_KEY found?", OPENROUTER_API_KEY is not None)
    print(" OPENROUTER_MODEL:", OPENROUTER_MODEL)

@app.post("/triage")
def do_triage(req: TriageRequest):
    result = triage(req.description)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result)
    return result

@app.get("/health")
def health():
    return {"status": "ok"}
