from openpyxl import Workbook
from io import BytesIO
import logging
from decimal import Decimal
from datetime import date, datetime
from typing import List, Any, Tuple


logger = logging.getLogger(__name__)

def safe_convert(value: Any) -> Any:
    """Convert DB values to Excel/JSON-safe Python types."""
    if isinstance(value, (str, int, float, bool, type(None))):
        return value
    elif isinstance(value, Decimal):
        return float(value)
    elif isinstance(value, (datetime, date)):
        return value.isoformat()
    else:
        logger.warning(f"Unsupported type {type(value)} found in result. Converting to string.")
        return str(value)

def format_query_results(rows: List[Any], columns: List[str]) -> List[List[Any]]:
    """Convert SQLAlchemy dict-like rows to a clean 2D list for Excel export."""
    formatted = []
    for row in rows:
        # Works for both dicts and SQLAlchemy Row objects
        formatted_row = [safe_convert(row[col]) for col in columns]
        formatted.append(formatted_row)
    return formatted


def result_to_excel(rows: list[list[Any]], columns: list[str]) -> BytesIO:
    wb = Workbook(write_only=True)
    ws = wb.create_sheet()
    ws.append(columns)  # Write header
    for row in rows:
        ws.append(row)   # Write data
    bio = BytesIO()
    try:
        wb.save(bio)
        bio.seek(0)
    except Exception as e:
        logger.error(f"Excel generation failed: {e}")
        raise
    return bio
