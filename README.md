# 🤖 AI Resume Screener Pro

## ▶️ HOW TO RUN IN VS CODE

### Step 1 — Open this folder in VS Code
File → Open Folder → select `ResumeScreenerAI`

### Step 2 — Open Terminal (Ctrl + `)

### Step 3 — Setup (run once)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 4 — Get FREE Gemini API Key
Go to https://aistudio.google.com → Sign in → Create API Key

### Step 5 — Open TWO terminals (click + in terminal panel)

#### Terminal 1 — Backend:
```
uvicorn main:app --reload
```
✅ Should show: Uvicorn running on http://0.0.0.0:8000

#### Terminal 2 — Frontend:
```
streamlit run app.py
```
✅ Browser opens at http://localhost:8501

### Step 6 — Use the app
- Paste API key in sidebar
- Click Ping Backend → Green Online ✅
- Paste job description
- Upload PDF resumes
- Click Screen Resumes 🚀

---

## 📁 All Files (Single Folder — No Subfolders)
```
ResumeScreenerAI/
├── main.py          ← FastAPI backend (run with uvicorn)
├── app.py           ← Streamlit frontend (run with streamlit)
├── screener.py      ← Gemini AI scoring
├── parser.py        ← PDF text extractor
├── database.py      ← SQLite history storage
├── requirements.txt ← All packages
├── .env.example     ← API key template
└── .streamlit/
    └── config.toml  ← Dark theme
```
