from decimal import InvalidOperation
from fastapi import FastAPI, UploadFile, HTTPException
from importers.import_service import choose_importer
from transactions.transaction_service import add_transactions_automatically, view_all_transactions, view_transaction_by_month, get_statistics_by_month
from pydantic import BaseModel
from io import BytesIO
from fastapi import Response
from datetime import datetime


app = FastAPI()
class ImportResponse(BaseModel):
    added_count: int
    duplicate_count: int


@app.post("/imports", response_model=ImportResponse)
def import_statement(file: UploadFile, source: str ='mono'):
    try:
        importer = choose_importer(file.filename, source)
        transactions = importer(file.file)
        added_count, duplicate_count = add_transactions_automatically(transactions)
        return ImportResponse(added_count=added_count, duplicate_count=duplicate_count)
    except (ValueError, KeyError, InvalidOperation) as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/transactions/export")
def export_transactions(month: int | None = None, year: int | None = None):
    if year is None: year = datetime.now().year
    if month is not None:
        try:
            df = view_transaction_by_month(month=month, to_save=False, year=year)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        filename = f"transactions_{year}_{month:02d}.xlsx"
    else:
        df = view_all_transactions(to_save=False)
        filename = "transactions_all.xlsx"
    if df.empty:
        raise HTTPException(status_code=404, detail="No transactions for this period")
    buffer = BytesIO()
    df.to_excel(buffer, index=False)
    return Response(
            content=buffer.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

@app.get("/statistics")
def get_statistics(month: int, year: int | None = None):
    if year is None: year = datetime.now().year
    try:
        income = get_statistics_by_month(month, year)
        return {"month": month, "year": year, "income": income}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))