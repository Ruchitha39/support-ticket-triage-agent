
# streamlit_app.py
import streamlit as st
import requests
from triage.triage_agent import triage, OPENROUTER_API_KEY, OPENROUTER_MODEL

st.set_page_config(page_title="Support Ticket Triage", layout="centered")
st.title("Support Ticket Triage Agent")

st.markdown("Use this UI to triage a ticket. Choose Local (direct) or call HTTP API.")

mode = st.radio("Mode", ["Local (direct)", "HTTP API (POST /triage)"], index=0)

description = st.text_area("Ticket description", height=160, value="")

if "raw_llm" not in st.session_state:
    st.session_state.raw_llm = None

col1, col2 = st.columns([1, 2])
with col1:
    st.write("LLM Status")
    if OPENROUTER_API_KEY:
        st.success("LLM key loaded")
        st.write(f"Model (env): {OPENROUTER_MODEL}")
    else:
        st.warning("LLM key not found — using fallback classifier")

with col2:
    if st.button("Triage"):
        if not description.strip():
            st.error("Enter a description first")
        else:
            with st.spinner("Triaging..."):
                if mode == "Local (direct)":
                    out = triage(description)
                else:
                    api_url = st.text_input("API URL", value="http://localhost:8000/triage")
                    try:
                        r = requests.post(api_url, json={"description": description}, timeout=15)
                        r.raise_for_status()
                        out = r.json()
                    except Exception as e:
                        out = {"error": "api_error", "message": str(e)}

                st.subheader("Result")
                st.json(out)

                # show helpful pieces
                if "summary" in out:
                    st.markdown(f"**Summary:** {out['summary']}")
                    st.markdown(f"**Category:** {out.get('category')}")
                    st.markdown(f"**Severity:** {out.get('severity')}")
                    st.markdown(f"**Next action:** {out.get('next_action')}")

                # show KB matches table if present
                if out.get("kb_matches"):
                    st.subheader("KB Matches")
                    for m in out["kb_matches"]:
                        st.markdown(f"- **{m['id']}** {m['title']} (score: {m['score']})")
                        st.caption(m['summary'])
                        st.write(f"Resolution: {m['resolution']}")
