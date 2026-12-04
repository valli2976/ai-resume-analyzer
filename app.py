import streamlit as st

from analyzer import analyze, extract_text
from database import get_history, save_result

st.set_page_config(page_title="AI Resume Analyzer")
st.title("AI Resume Analyzer")

upload = st.file_uploader("Resume", type=["pdf", "docx", "txt"])
job = st.text_area("Job description", height=200)
semantic = st.checkbox("Use semantic matching (needs sentence-transformers)")

if st.button("Analyze"):
    if not upload or not job.strip():
        st.warning("Add both a resume and a job description.")
        st.stop()
    try:
        resume = extract_text(upload.name, upload.getvalue())
        result = analyze(resume, job, semantic)
        save_result(result)
    except Exception as error:
        st.error(f"Could not analyze this file: {error}")
        st.stop()

    st.metric("Match score", f"{result['score']}/100")
    st.progress(result["score"] / 100)
    st.caption(f"Text similarity method: {result['method']}")
    left, right = st.columns(2)
    left.subheader("Matched skills")
    left.write(", ".join(result["matched"]) or "None found")
    right.subheader("Missing skills")
    right.write(", ".join(result["missing"]) or "None found")
    st.subheader("Suggestions")
    for tip in result["tips"] or ["No obvious gaps found."]:
        st.write(f"- {tip}")

history = get_history()
if history:
    st.subheader("Recent analyses")
    st.dataframe(history)
