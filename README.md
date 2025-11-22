# Support Ticket Triage Agent

A complete AI-powered system for triaging customer support tickets using:

* FastAPI backend (HTTP API)
* Streamlit frontend (UI)
* OpenRouter LLM for smart classification
* Fallback rule-based classifier when LLM is unavailable
* Keyword-based Knowledge Base (KB) search

This README explains how to install, configure, and run the entire project.



## Features Completed

### AI Ticket Classification

* Summary extraction (LLM-based)
* Category prediction (Bug, Billing, Login, etc.)
* Severity prediction (Low to Critical)

### Knowledge Base Integration

* Local JSON KB file
* Keyword-based similarity scoring
* Returns top matching known issues

### Decision Engine

* Determines `known_issue` vs `new_issue`
* Suggests next action:

  * Attach KB article
  * Escalate to backend team
  * Ask customer for logs or screenshots

### Two Execution Modes

1. FastAPI server (`/triage` endpoint)
2. Streamlit UI (local triage or HTTP API)

### No LLM Toggle

The project always uses LLM when available. If the LLM is unavailable, it automatically falls back to rule-based classification.



# Requirements

Install these before running the project:

* Python 3.10–3.12
* pip
* OpenRouter API key

Install all Python dependencies:
pip install -r requirements.txt


# OpenRouter API Key Setup

### 1. Create an API key

Visit: [https://openrouter.ai/keys](https://openrouter.ai/keys)

### 2. Add your key to environment variables

Windows PowerShell:

setx OPENROUTER_API_KEY "your_key_here"
setx OPENROUTER_MODEL "openai/gpt-4o-mini"


Restart the terminal after running these commands.

### 3. Verify the environment variables


echo $env:OPENROUTER_API_KEY
echo $env:OPENROUTER_MODEL


# .env File Setup 

You also use a `.env` file.

Create `.env` in the project root:


OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=openai/gpt-4o-mini


`python-dotenv` will load this file automatically.



# Creating a Virtual Environment

### Windows (PowerShell):
python -m venv .venv
.\.venv\Scripts\activate


### macOS/Linux:
python3 -m venv .venv
source .venv/bin/activate


### Install dependencies:
pip install -r requirements.txt

# Run the Project in 2 separate terminals 

## 1. Start the FastAPI Server
uvicorn api:app --reload --port 8000

* The API will be available at:
http://localhost:8000/docs


### Example POST Request
POST /triage
Content-Type: application/json

{
  "description": "Checkout fails when adding more than two items"
}


## 2. Start the Streamlit App
streamlit run streamlit_app.py


Streamlit will run at:
http://localhost:8501




# Using the Streamlit UI

The UI supports two modes:

* Local (direct): runs triage inside Python
* HTTP API: calls FastAPI at `/triage`

The UI displays:

* Summary
* Category
* Severity
* KB matches
* Final classification
* Next action suggestion

LLM is always used if available; otherwise, fallback classification is used.



# Running Backend and Frontend Separately

Open two terminals. Make sure you get into environment created and activate it (common for both fastapi server and streamlit), for FastAPISErver use - uvicorn api:app --reload --port 8000 and for streamlit use - streamlit run streamlit_app.py

### Terminal 1: Start FastAPI
uvicorn api:app --reload --port 8000


### Terminal 2: Start Streamlit
streamlit run streamlit_app.py


Streamlit communicates with FastAPI's `/triage` endpoint (defined in the API), while FastAPI provides two built‑in documentation UIs:

**Swagger UI (default):**
http://localhost:8000/docs


**ReDoc documentation:**
http://localhost:8000/redoc


Swagger UI is interactive and lets you test the `/triage` endpoint directly from the browser.
FastAPI's interactive documentation is available at:
http://localhost:8000/docs


To submit requests from Streamlit to FastAPI, the Streamlit app sends POST requests to:
http://localhost:8000/triage


# Testing

### Test 1: LLM Working

Use a long descriptive ticket:

When customers open the lunar calendar widget before checkout, the UI becomes unresponsive and no network request is sent...


Expected result: summary rewritten by the LLM.

### Test 2: Fallback Mode

Disable your internet or unset the API key. The system will fall back to rule-based logic.


# Troubleshooting

### LLM not responding

* Check your internet connection
* Verify DNS resolution:

nslookup openrouter.ai 1.1.1.1

* Restart terminal after using `setx`
* Ensure `.env` file is correct

### Virtual environment issues

Windows: .\.venv\Scripts\activate




# Project Structure

support-ticket-triage-agent/
│
├── api.py               # FastAPI server
├── streamlit_app.py     # Streamlit UI
├── triage/
│   ├── triage_agent.py  # LLM, fallback, KB logic
│   └── kb.json          # Knowledge base
├── requirements.txt
├── README.md
└── .env 




# Completed Work Summary

* FastAPI triage endpoint implemented
* Streamlit UI integrated
* OpenRouter LLM connected
* Fallback classifier implemented
* KB search implemented
* End‑to‑end triage workflow completed
* README and environment setup documented


