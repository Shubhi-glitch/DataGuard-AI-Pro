from fpdf import FPDF
import openpyxl
from openpyxl.styles import PatternFill, Font
from datetime import datetime
from io import BytesIO


def latin(text) -> str:
    """The built-in PDF fonts only cover Latin-1; anything else becomes "?"."""
    return str(text).encode("latin-1", "replace").decode("latin-1")


class ReportGenerator:
    def __init__(self, analysis: dict):
        self.analysis = analysis

    def generate_pdf(self):
        pdf = FPDF()
        pdf.add_page()

        # Title
        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(0, 15, "DataGuard AI Pro - Quality Report", new_x="LMARGIN", new_y="NEXT", align="C")

        # Date
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", new_x="LMARGIN", new_y="NEXT", align="C")
        pdf.ln(5)

        # Quality Score
        score = self.analysis.get("quality_score", 0)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(0, 128, 0) if score >= 70 else pdf.set_text_color(255, 0, 0)
        pdf.cell(0, 12, f"Overall Quality Score: {score}/100", new_x="LMARGIN", new_y="NEXT", align="C")
        pdf.ln(5)

        # Basic Info
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, "Dataset Overview", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        info = self.analysis.get("basic_info", {})
        pdf.cell(0, 8, f"Total Rows: {info.get('rows', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 8, f"Total Columns: {info.get('columns', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 8, f"Size in memory: {info.get('size_kb', 'N/A')} KB", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

        # Missing Values
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, "Missing Values", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        missing = self.analysis.get("missing_values", {})
        if missing:
            for col, data in missing.items():
                pdf.cell(0, 8, latin(f"  - {col}: {data['count']} missing ({data['percentage']}%)"), new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.cell(0, 8, "  No missing values found!", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

        # Duplicates
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, "Duplicate Rows", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        dups = self.analysis.get("duplicates", {})
        pdf.cell(0, 8, f"  Count: {dups.get('count', 0)} ({dups.get('percentage', 0)}%)", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

        # Anomalies
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, "Anomalies Detected", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        anomalies = self.analysis.get("anomalies", {})
        pdf.cell(0, 8, f"  Total Anomalies: {anomalies.get('total_anomalies', 0)}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 8, f"  Anomaly %: {anomalies.get('anomaly_percentage', 0)}%", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

        # AI Suggestions
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, "AI Suggestions", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        suggestions = self.analysis.get("ai_suggestions") or "No AI suggestions for this report."
        # Handle long text
        pdf.multi_cell(0, 7, latin(suggestions[:1500]))

        # Save
        return bytes(pdf.output())

    def generate_excel(self):
        wb = openpyxl.Workbook()

        # Sheet 1 - Overview
        ws1 = wb.active
        ws1.title = "Overview"
        ws1["A1"] = "DataGuard AI Pro - Quality Report"
        ws1["A1"].font = Font(bold=True, size=14)

        info = self.analysis.get("basic_info", {})
        ws1["A3"] = "Metric"
        ws1["B3"] = "Value"
        ws1["A3"].font = Font(bold=True)
        ws1["B3"].font = Font(bold=True)

        ws1["A4"] = "Quality Score"
        ws1["B4"] = f"{self.analysis.get('quality_score', 0)}/100"
        ws1["A5"] = "Total Rows"
        ws1["B5"] = info.get("rows", 0)
        ws1["A6"] = "Total Columns"
        ws1["B6"] = info.get("columns", 0)
        ws1["A7"] = "Size in memory (KB)"
        ws1["B7"] = info.get("size_kb", 0)

        # Sheet 2 - Missing Values
        ws2 = wb.create_sheet("Missing Values")
        ws2["A1"] = "Column"
        ws2["B1"] = "Missing Count"
        ws2["C1"] = "Missing %"
        for cell in ["A1", "B1", "C1"]:
            ws2[cell].font = Font(bold=True)
            ws2[cell].fill = PatternFill("solid", fgColor="FFC000")

        missing = self.analysis.get("missing_values", {})
        for i, (col, data) in enumerate(missing.items(), start=2):
            ws2[f"A{i}"] = col
            ws2[f"B{i}"] = data["count"]
            ws2[f"C{i}"] = f"{data['percentage']}%"

        # Sheet 3 - Anomalies
        ws3 = wb.create_sheet("Anomalies")
        ws3["A1"] = "Metric"
        ws3["B1"] = "Value"
        ws3["A1"].font = Font(bold=True)
        ws3["B1"].font = Font(bold=True)
        anomalies = self.analysis.get("anomalies", {})
        ws3["A2"] = "Total Anomalies"
        ws3["B2"] = anomalies.get("total_anomalies", 0)
        ws3["A3"] = "Anomaly Percentage"
        ws3["B3"] = f"{anomalies.get('anomaly_percentage', 0)}%"

        # Save
        buffer = BytesIO()
        wb.save(buffer)
        return buffer.getvalue()
