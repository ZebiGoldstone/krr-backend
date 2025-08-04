import uvicorn
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.db import get_db
from app.excel import result_to_excel, format_query_results
import logging

logger = logging.getLogger(__name__)
app = FastAPI(title="ExcelGenerator")


@app.get("/generate-excel/")
async def generate_excel(
    query: str,
    db=Depends(get_db),
):
    """
    Example: /generate-excel/?query=SELECT+id,+name+FROM+users
    """
    try:
        logger.info(db)
        logger.info(f"Executing query: {query}")
        print(f"Executing query: {query}")
        if not query.strip().lower().startswith("select"):
            raise HTTPException(status_code=400, detail="Only SELECT queries are allowed")
        result = await db.execute(text(query))
        rows_raw = result.fetchall()
        columns = list(result.keys())
        # Format rows as list of dicts for easier handling
        rows = [dict(zip(columns, row)) for row in rows_raw]
        print(rows)
        print(f"Columns: {columns}")
    except SQLAlchemyError as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(status_code=400, detail="Invalid query or database error")

    if not rows:
        logger.info("Query returned no data")
        raise HTTPException(status_code=404, detail="No records found")

    # Now rows and columns are formatted and ready for Excel export
    print(f"Rows: {rows}")
    formatted_rows = format_query_results(rows, columns)
    print(f"Formatted rows: {formatted_rows}")
    excel_io = result_to_excel(formatted_rows, columns)

    # excel_io = result_to_excel(rows, columns)

    headers = {
        "Content-Disposition": "attachment; filename=report.xlsx"
    }
    return StreamingResponse(excel_io, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers=headers)

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
