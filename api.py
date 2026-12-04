"""REST API for the analyzer. Run: uvicorn api:app --reload"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from analyzer import analyze
from database import get_history, save_result

app = FastAPI(title="AI Resume Analyzer API")


class AnalyzeRequest(BaseModel):
    resume_text: str
    job_description: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze_resume(request: AnalyzeRequest):
    try:
        result = analyze(request.resume_text, request.job_description)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    save_result(result)
    return result


@app.get("/history")
def history():
    return get_history()
