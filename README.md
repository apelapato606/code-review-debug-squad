# Code Review & Debug Squad

A local Streamlit application that coordinates four Groq-powered agents:

- **Bug Finder** — identifies likely defects, security risks, and edge cases.
- **Style/Lint Reviewer** — provides actionable readability and maintainability feedback.
- **Code Fixer** — proposes corrected source using the review findings.
- **Test Writer** — generates tests aimed at expected behavior and reported issues.

Optional project context is indexed in a local **ChromaDB** collection. Embeddings use a HuggingFace Sentence Transformers model and are computed on your machine. Only the reviewed source and retrieved context are sent to Groq for generation.

Link for Live Website: https://code-review-debug-squad-z62tbzyt5ixb3fangzr3we.streamlit.app/

Interface
<img width="1401" height="792" alt="Screenshot 2026-11-29 at 10 35 10 PM" src="https://github.com/user-attachments/assets/b3061c69-1268-4b17-88ce-0d5c64acc0de" />
<img width="1408" height="797" alt="Screenshot 2026-11-29 at 10 35 27 PM" src="https://github.com/user-attachments/assets/3fb08a4c-5cb1-4e1a-bac2-106cd083fee1" />
## Requirements

- Python 3.9 or newer
- A Groq API key from [console.groq.com](https://console.groq.com/)
- Internet access on first run to download Python packages and the embedding model

## Run locally

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `GROQ_API_KEY` to your key. Then start the app:

```bash
streamlit run app.py
```

Streamlit prints a local URL (usually `http://localhost:8501`). You can also paste the key into the sidebar for the current session instead of storing it in `.env`.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | empty | API credential; never committed |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Groq chat model identifier |
| `CHROMA_DIR` | `./.chroma` | Local persistent vector database directory |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | HuggingFace embedding model |

The `.chroma/` index and `.env` are git-ignored. Add related source files in the sidebar to retrieve project context. Uploaded context is embedded locally and retained in the local ChromaDB folder. To clear the index, stop Streamlit and remove `.chroma/`.

## Project layout

```text
app.py                 Streamlit interface
agents/                Four agents, prompts, Groq client, orchestration
rag/code_index.py      ChromaDB persistence and retrieval
.env.example           Environment variable template
requirements.txt       Python dependencies
```

## Notes

- The embedding model is downloaded by Sentence Transformers on first use; model files are cached by HuggingFace in the normal user cache.
- This is an AI-assisted review. Validate generated changes and tests in your own project before using them.
- The app does not execute uploaded code or generated tests.
