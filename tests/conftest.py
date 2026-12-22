import os
import sys
import tempfile
from pathlib import Path

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["GROQ_API_KEY"] = ""  # tests never call the AI service
sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))
