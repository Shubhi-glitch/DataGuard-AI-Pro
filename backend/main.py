from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
from analyzer import DataAnalyzer
from ai_engine import AIEngine
from report_generator import ReportGenerator
from database import init_db, save_analysis, get_history

app = FastAPI(title="DataGuard AI Pro", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB on startup
init_db()

@app.get("/")
def root():
    return {"message": "DataGuard AI Pro is running 🚀"}

@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    # Read file
    content = await file.read()
    
    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        elif file.filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(content))
        elif file.filename.endswith(".json"):
            df = pd.read_json(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, 
                              detail="Only CSV, Excel, JSON supported")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Run analysis
    analyzer = DataAnalyzer(df)
    analysis = analyzer.run_full_analysis()
    
    # Get AI suggestions
    ai = AIEngine()
    suggestions = ai.get_suggestions(analysis)
    analysis["ai_suggestions"] = suggestions
    
    # Save to DB
    save_analysis(file.filename, analysis)
    
    return analysis

@app.post("/query")
async def natural_language_query(payload: dict):
    question = payload.get("question")
    analysis = payload.get("analysis")
    
    ai = AIEngine()
    answer = ai.answer_question(question, analysis)
    return {"answer": answer}

@app.post("/report")
async def generate_report(payload: dict):
    analysis = payload.get("analysis")
    report_type = payload.get("type", "pdf")  # pdf or excel
    
    generator = ReportGenerator(analysis)
    
    if report_type == "pdf":
        path = generator.generate_pdf()
    else:
        path = generator.generate_excel()
    
    return {"report_path": path}

@app.get("/history")
async def get_analysis_history():
    return get_history()