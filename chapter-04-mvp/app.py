"""Five nodes, with session-only history for the invited synthetic-data demo."""
import hmac
import logging
import uuid
from datetime import datetime, timezone
import streamlit as st
from config import MAX_ROLE_CHARS
from demo_budget import DemoBudget
from roast import RoastError, create_client, is_resume, parse_score, roast_resume
from ingest import IngestError, extract_resume_text

st.set_page_config(page_title="ResumeRoast", page_icon="🔥")

@st.cache_resource
def resources():
    return create_client(st.secrets["OPENAI_API_KEY"]), DemoBudget()

# ---- Node 1: LANDING ----
st.title("ResumeRoast 🔥")
st.subheader("Find unclear resume bullets and get specific suggestions.")
st.info("Invited demo: use only the supplied synthetic resumes. Feedback lasts only for this active session; refreshing or restarting can clear it.")

# ---- Node 2: AUTH / SESSION START ----
# A shared demo code controls access; it does not verify a person's identity.
if not st.session_state.get("demo_admitted"):
    code = st.text_input("Demo access code", type="password")
    consent = st.checkbox("I will use only synthetic resume data in this demo.")
    if st.button("Start roasting"):
        expected = st.secrets.get("DEMO_ACCESS_CODE", "")
        if not expected:
            st.error("The demo operator must configure an access code.")
        elif consent and hmac.compare_digest(code.encode(), expected.encode()):
            st.session_state.demo_admitted = True
            st.session_state.session_id = uuid.uuid4().hex
            st.session_state.history = []
            st.rerun()
        else:
            st.error("Check the demo code and synthetic-data acknowledgement.")
    st.stop()

# ---- Node 3: HOME ----
# Never load another visitor's CSV records from an email supplied in the UI.
for r in reversed(st.session_state.history):
    with st.expander(f"{r['target_role']} - scored {r['score']}/10"):
        st.markdown(r["roast_text"])

# ---- Node 4: INPUT ----
uploaded = st.file_uploader("Upload a synthetic resume (PDF)", type=["pdf"], max_upload_size=2)
role = st.text_input("Target role (e.g., Senior Data Analyst)", max_chars=MAX_ROLE_CHARS)

# ---- Node 5: OUTPUT ----
if uploaded and st.button("Roast it 🔥"):
    try:
        role_clean = role.strip()
        if not role_clean or len(role_clean) > MAX_ROLE_CHARS:
            raise IngestError(f"Enter a role title of 1-{MAX_ROLE_CHARS} characters.")
        client, budget = resources()
        with st.spinner("Reading your resume..."):
            text = extract_resume_text(uploaded)
            if not is_resume(client, text, budget.reserve):
                raise IngestError("The automatic check did not recognize this as a resume. Try a simpler text export; ask the operator to inspect repeated false rejections.")
        with st.spinner("Preparing a specific critique..."):
            result = roast_resume(client, text, role_clean, budget.reserve)
        record = dict(target_role=role_clean, score=parse_score(result),
                      roast_text=result, created_at=datetime.now(timezone.utc).isoformat())
        st.session_state.history.append(record)
        st.session_state.latest_result = result
    except (IngestError, RoastError) as exc:
        st.error(str(exc))
    except Exception as exc:
        logging.getLogger(__name__).warning("Demo failure: type=%s", type(exc).__name__)
        st.error("The demo could not finish. Please ask the operator to check it.")
if "latest_result" in st.session_state:
    st.markdown(st.session_state.latest_result)
