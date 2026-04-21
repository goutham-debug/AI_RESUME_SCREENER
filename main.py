import os
import sys
import tempfile
from typing import List

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

# Ensure the project root is always on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import clear_history, get_history, init_db, save_screening
from parser import extract_text_from_pdf
from screener import score_resume

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI Resume Screener API",
    description="Resume screening powered by Google Gemini 1.5 Flash",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    init_db()
    print("\n✅  AI Resume Screener API ready at http://localhost:8000")
    print("📖  Swagger docs  →  http://localhost:8000/docs\n")


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "🚀 AI Resume Screener API is running", "version": "2.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/screen")
async def screen_resumes(
    files: List[UploadFile] = File(...),
    job_description: str = Form(...),
    api_key: str = Form(default=""),
):
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description is required.")
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 resumes per batch.")

    results = []

    for upload in files:
        if not upload.filename.lower().endswith(".pdf"):
            results.append({"filename": upload.filename, "error": "Only PDF files supported.", "score": 0, "recommendation": "Reject"})
            continue

        tmp_path = None
        try:
            content = await upload.read()
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(content)
                tmp_path = tmp.name

            resume_text = extract_text_from_pdf(tmp_path)

            if not resume_text or len(resume_text.strip()) < 50:
                results.append({"filename": upload.filename, "error": "Could not extract text (possibly scanned/image PDF).", "score": 0, "recommendation": "Reject"})
                continue

            result = score_resume(resume_text, job_description, api_key or None)
            result["filename"] = upload.filename
            results.append(result)

        except Exception as exc:
            results.append({"filename": upload.filename, "error": str(exc), "score": 0, "recommendation": "Reject"})
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    results.sort(key=lambda r: r.get("score", 0), reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1

    try:
        save_screening(job_description, results)
    except Exception as e:
        print(f"[Warning] DB save failed: {e}")

    return {
        "results": results,
        "total": len(results),
        "shortlisted": sum(1 for r in results if r.get("recommendation") == "Shortlist"),
        "maybe":       sum(1 for r in results if r.get("recommendation") == "Maybe"),
        "rejected":    sum(1 for r in results if r.get("recommendation") == "Reject"),
    }


@app.get("/history")
def history():
    try:
        return {"history": get_history()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/history")
def delete_history():
    try:
        clear_history()
        return {"message": "History cleared."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
