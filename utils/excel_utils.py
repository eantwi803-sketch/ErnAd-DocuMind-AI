# ─── ErnAd DocuMind AI — Excel Utilities ─────────────────────────────────────

import pandas as pd
import io
from io import StringIO


def csv_text_to_excel(csv_text: str) -> bytes:
    """Convert CSV text string into downloadable Excel bytes."""
    try:
        df = pd.read_csv(StringIO(csv_text))
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="ErnAd DocuMind")
        return output.getvalue()
    except Exception as e:
        return b""


def read_excel(file) -> str:
    """Read an uploaded Excel file and return as CSV string."""
    try:
        df = pd.read_excel(file)
        return df.to_csv(index=False)
    except Exception as e:
        return f"Error reading Excel: {str(e)}"


def read_excel_rows(file) -> list:
    """Return each row of an Excel file as a dictionary."""
    try:
        df = pd.read_excel(file)
        return df.to_dict(orient="records")
    except Exception as e:
        return []


def get_excel_summary(csv_text: str) -> dict:
    """Return basic stats about the Excel data."""
    try:
        df = pd.read_csv(StringIO(csv_text))
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns),
        }
    except:
        return {}