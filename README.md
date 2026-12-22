# 🛡️ DataGuard AI Pro

[![tests](https://github.com/Shubhi-glitch/DataGuard-AI-Pro/actions/workflows/tests.yml/badge.svg)](https://github.com/Shubhi-glitch/DataGuard-AI-Pro/actions/workflows/tests.yml)

Upload a CSV, Excel or JSON file and get a quality score from 0 to 100, the reasons behind it, and a report you can share. The checks run without any API key. An optional AI layer suggests fixes and answers questions.

![Analysis of the sample dataset](docs/analysis.png)

Try it with [`examples/sample_orders.csv`](examples/sample_orders.csv): 409 invented orders with 28 missing prices, 9 duplicates and 3 planted outliers. DataGuard finds all of them and scores the file 86.5.

---

## ✨ Features

- 📁 **Multi-format Upload** — CSV, Excel (.xlsx/.xls), and JSON support
- 🔍 **Automated Quality Checks**
  - Missing value detection with column-level breakdown
  - Duplicate row detection
  - Inconsistency detection (mixed case, extra spaces)
  - Outlier rows, using Isolation Forest with a fixed cut-off, so clean data is not marked down
- 📊 **Quality Score** — A single 0–100 score summarizing dataset health
- 🤖 **AI-Powered Suggestions** — Get specific, actionable fixes powered by Groq's Llama 3.3
- 💬 **Ask AI** — Query your dataset in plain English (e.g. *"Which columns have the most missing data?"*)
- 📋 **Executive Summary** — One-click, stakeholder-friendly summary of dataset health
- 📄 **Exportable Reports** — Download PDF and Excel quality reports
- 📜 **Analysis History** — Track past analyses stored in a local SQLite database

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Streamlit, Plotly |
| **Backend** | FastAPI, Uvicorn |
| **Data Processing** | Pandas, NumPy |
| **Machine Learning** | Scikit-learn (Isolation Forest) |
| **AI Engine** | Groq API (Llama 3.3 70B) |
| **Database** | SQLite + SQLAlchemy |
| **Reports** | FPDF2 (PDF), OpenPyXL (Excel) |

---

## 🏗️ Architecture

```
DataGuard-AI-Pro/
├── backend/
│   ├── main.py              # FastAPI app & API routes
│   ├── analyzer.py          # Core data quality analysis engine
│   ├── ai_engine.py         # Groq AI integration
│   ├── report_generator.py  # PDF & Excel report generation
│   └── database.py          # SQLite persistence layer
├── frontend/
│   └── app.py                # Streamlit UI
├── requirements.txt
└── README.md
```

**Flow:** User uploads a dataset → FastAPI backend runs statistical analysis → AI engine generates suggestions → Results are visualized in Streamlit → Reports can be exported on demand.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Optional: a free [Groq API key](https://console.groq.com) for the AI features

### Installation

```bash
git clone https://github.com/Shubhi-glitch/DataGuard-AI-Pro.git
cd DataGuard-AI-Pro
pip install -r requirements.txt
```

### Set Up Environment Variables

Only needed for the AI features:

```bash
cp backend/.env.example backend/.env   # then add your key
```

### Run the Backend

```bash
cd backend
uvicorn main:app --reload
```

Backend runs at `http://127.0.0.1:8000`

### Run the Frontend

In a new terminal:

```bash
cd frontend
streamlit run app.py
```

Frontend opens automatically at `http://localhost:8501`

---

## 📊 How It Works

1. **Upload** a CSV, Excel, or JSON dataset
2. The backend runs a full quality scan — missing values, duplicates, anomalies, inconsistencies
3. A **quality score** starts at 100 and loses points for each problem (table below)
4. AI generates **specific suggestions** to fix detected issues
5. Use **Ask AI** to query the dataset in natural language
6. Download a **PDF or Excel report** to share with your team

---

### Scoring

| Problem | Points lost | Most |
|---|---|---|
| Missing cells | 2 per 1% | 30 |
| Duplicate rows | 2 per 1% | 20 |
| Columns with inconsistent text | 5 each | 25 |
| Outlier rows | 1 per 1% | 25 |

---

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## 🎯 Use Cases

- Pre-processing validation before feeding data into ML pipelines
- Quick data quality audits for analysts and data engineers
- Generating stakeholder-friendly summaries of dataset health
- Educational tool for understanding common data quality issues

---

## 📌 Roadmap

- [ ] Multi-file comparison & cross-file relationship detection
- [ ] Role-based access control
- [ ] REST API documentation via Swagger
- [ ] Docker deployment support

---

## 👩‍💻 Author

**Shubhi Tiwari**
AI Engineer · Software Developer · Data Analytics Enthusiast

[LinkedIn](https://www.linkedin.com/in/shubhi-tiwari-a12028254) · [Portfolio](https://shubhitiwari.edgeone.app/) · [GitHub](https://github.com/Shubhi-glitch)

---

## 📄 License

This project is open source and available for educational and demonstration purposes.
