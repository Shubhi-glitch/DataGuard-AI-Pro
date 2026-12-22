from sqlalchemy import create_engine, Column, String, Float, DateTime, Integer, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import json
import os

Base = declarative_base()
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///dataguard.db"))
Session = sessionmaker(bind=engine)

class AnalysisRecord(Base):
    __tablename__ = "analyses"
    id = Column(Integer, primary_key=True)
    filename = Column(String)
    quality_score = Column(Float)
    analysis_data = Column(Text)
    created_at = Column(DateTime, default=datetime.now)

def init_db():
    Base.metadata.create_all(engine)

def save_analysis(filename: str, analysis: dict):
    session = Session()
    record = AnalysisRecord(
        filename=filename,
        quality_score=analysis.get("quality_score", 0),
        analysis_data=json.dumps(analysis)
    )
    session.add(record)
    session.commit()
    session.close()

def get_history():
    session = Session()
    records = session.query(AnalysisRecord).order_by(
        AnalysisRecord.created_at.desc()
    ).all()
    session.close()
    return [
        {
            "id": r.id,
            "filename": r.filename,
            "quality_score": r.quality_score,
            "created_at": str(r.created_at)
        }
        for r in records
    ]
