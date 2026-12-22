import io
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import FastAPI, File, HTTPException, Response, UploadFile
from pydantic import BaseModel

from ai_engine import AIEngine, AIUnavailable
from analyzer import DataAnalyzer
from database import get_history, init_db, save_analysis
from report_generator import ReportGenerator

READERS = {".csv": pd.read_csv, ".xlsx": pd.read_excel, ".xls": pd.read_excel, ".json": pd.read_json}


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="DataGuard AI Pro", version="2.1.0", lifespan=lifespan)


class Question(BaseModel):
    question: str
    analysis: dict


class ReportRequest(BaseModel):
    analysis: dict
    type: Literal["pdf", "excel"] = "pdf"


@app.get("/")
def root():
    return {"message": "DataGuard AI Pro is running"}


@app.post("/analyze")
def analyze_file(file: UploadFile = File(...)):
    reader = READERS.get(Path(file.filename or "").suffix.lower())
    if reader is None:
        raise HTTPException(400, "Only CSV, Excel and JSON files are supported")

    try:
        analysis = DataAnalyzer(reader(io.BytesIO(file.file.read()))).run_full_analysis()
    except Exception as exc:  # any parser can fail on a damaged file; the reason goes back to the user
        raise HTTPException(400, f"Could not analyse this file: {exc}") from exc

    # The quality checks never depend on the AI service being available.
    try:
        analysis["ai_suggestions"] = AIEngine().get_suggestions(analysis)
    except AIUnavailable as exc:
        analysis["ai_suggestions"] = ""
        analysis["ai_notice"] = str(exc)

    save_analysis(file.filename, analysis)
    return analysis


@app.post("/query")
def natural_language_query(body: Question):
    try:
        return {"answer": AIEngine().answer_question(body.question, body.analysis)}
    except AIUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc


@app.post("/report")
def generate_report(body: ReportRequest):
    generator = ReportGenerator(body.analysis)
    if body.type == "pdf":
        return Response(generator.generate_pdf(), media_type="application/pdf")
    return Response(
        generator.generate_excel(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.get("/history")
def get_analysis_history():
    return get_history()
