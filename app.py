"""Code Review & Debug Squad — Streamlit interface."""
from pathlib import Path
import os

import streamlit as st
from dotenv import load_dotenv

from agents.groq_client import GroqAssistant
from agents.squad import ReviewSquad
from rag.code_index import CodeIndex

load_dotenv()
api_key = os.getenv("GROQ_API_KEY", "")
model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

st.set_page_config(page_title="Code Review & Debug Squad", page_icon="🛠️", layout="wide")

st.markdown("""
<style>
  .block-container {max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem;}
  .hero {padding: 1.6rem 1.8rem; border-radius: 18px; background: linear-gradient(120deg,#111827,#1e3a5f); color: white; margin-bottom: 1.2rem;}
  .hero h1 {margin: 0; font-size: 2.1rem;}
  .hero p {color: #cbd5e1; margin: .5rem 0 0;}
  div[data-testid="stMetric"] {background: #f8fafc; border: 1px solid #e2e8f0; padding: 14px; border-radius: 12px;}
</style>
<div class="hero"><h1>🛠️ Code Review &amp; Debug Squad</h1><p>Four focused AI agents. One clearer, safer codebase.</p></div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Workspace")
    st.subheader("Project context (RAG)")
    context_files = st.file_uploader("Add related source files", type=["py", "js", "ts", "tsx", "jsx", "java", "go", "rs", "cpp", "h", "cs", "rb", "php", "md", "txt", "json", "yaml", "yml"], accept_multiple_files=True, help="Files are indexed locally with ChromaDB and used as relevant context for the agents.")
    st.caption("Embeddings are generated locally with HuggingFace Sentence Transformers. The first run downloads the model.")

col1, col2 = st.columns([1.25, .75], gap="large")
with col1:
    st.subheader("Code to review")
    upload = st.file_uploader("Upload a source file", type=["py", "js", "ts", "tsx", "jsx", "java", "go", "rs", "cpp", "h", "cs", "rb", "php", "sql", "sh", "html", "css"], key="target_file")
    language_options = ["python", "javascript", "typescript", "java", "go", "rust", "c++", "c#", "ruby", "php", "sql", "bash", "html", "css", "other"]
    if upload:
        suffix_map = {".py": "python", ".js": "javascript", ".ts": "typescript", ".tsx": "typescript", ".jsx": "javascript", ".java": "java", ".go": "go", ".rs": "rust", ".cpp": "c++", ".h": "c++", ".cs": "c#", ".rb": "ruby", ".php": "php", ".sql": "sql", ".sh": "bash", ".html": "html", ".css": "css"}
        default_language = suffix_map.get(Path(upload.name).suffix.lower(), "python")
        initial_code = upload.getvalue().decode("utf-8", errors="replace")
    else:
        default_language, initial_code = "python", ""
    language = st.selectbox("Language", language_options, index=language_options.index(default_language) if default_language in language_options else 0)
    code = st.text_area("Source", value=initial_code, height=430, placeholder="Paste code here or upload a source file…", label_visibility="collapsed")

with col2:
    st.subheader("Run your squad")
    st.markdown("Choose which follow-up agents to run after the initial review.")
    run_fix = st.checkbox("🩹 Code Fixer", value=True, help="Produces a corrected version based on the review findings.")
    run_tests = st.checkbox("🧪 Test Writer", value=True, help="Creates tests for expected behavior and reported issues.")
    st.markdown("**Review agents**\n\n🐞 Bug Finder\n\n✨ Style/Lint Reviewer")
    st.caption("Both review agents always run. Fixer and Test Writer use their findings as input.")
    review_clicked = st.button("🔍 Review code", type="primary", use_container_width=True)

if review_clicked:
    if not code.strip():
        st.warning("Add or upload some code before starting the review.")
    elif not api_key.strip():
        st.error("GROQ_API_KEY is not configured. Add it to your .env file and restart the app.")
    else:
        try:
            context = ""
            if context_files:
                with st.status("Indexing project context locally…", expanded=False) as status:
                    index = CodeIndex(os.getenv("CHROMA_DIR", "./.chroma"), os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"))
                    items = [(f.name, f.getvalue().decode("utf-8", errors="replace")) for f in context_files]
                    count = index.index_files(items)
                    matches = index.search(code[:6000], limit=4)
                    context = "\n\n".join(f"File: {m['path']}\n{m['text']}" for m in matches)
                    status.update(label=f"Retrieved relevant context from {len(matches)} chunks ({count} indexed).", state="complete")
            with st.spinner("The squad is reviewing your code…"):
                assistant = GroqAssistant(api_key, model)
                results = ReviewSquad(assistant).review(code, language, context, run_fix, run_tests)
            st.session_state["review_results"] = results
            st.session_state["review_language"] = language
        except Exception:
            st.error("The review could not be completed. Verify your Groq configuration and try again.")

results = st.session_state.get("review_results")
if results:
    st.divider()
    st.subheader("Squad report")
    agent_labels = {"bugs": "🐞 Bug Finder", "style": "✨ Style/Lint Reviewer", "fix": "🩹 Code Fixer", "tests": "🧪 Test Writer"}
    tabs = st.tabs([agent_labels[key] for key in results])
    for tab, key in zip(tabs, results):
        with tab:
            st.markdown(results[key])
            st.download_button(f"Download {agent_labels[key].split(' ', 1)[1]} report", results[key], file_name=f"{key}_report.md", mime="text/markdown", key=f"download_{key}")
    st.caption("Review output is AI generated. Inspect suggested changes before applying them.")
else:
    st.divider()
    metric_cols = st.columns(4)
    for column, title, description in zip(metric_cols, ["Bug Finder", "Style/Lint Reviewer", "Code Fixer", "Test Writer"], ["Find correctness risks", "Spot maintainability issues", "Apply suggested changes", "Cover behavior with tests"]):
        with column:
            st.metric(title, "Ready")
            st.caption(description)
