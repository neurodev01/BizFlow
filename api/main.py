from decimal import InvalidOperation
from fastapi import FastAPI, UploadFile, HTTPException, Response, Request
from importers.import_service import choose_importer
from transactions.transaction_service import (add_transactions_automatically, view_transactions,
                                            get_statistics, set_transaction_exclusion)
from pydantic import BaseModel, Field
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from datetime import datetime
from typing import Literal
from fastapi.middleware.cors import CORSMiddleware
from excel_formatters.formatter_service import get_excel_formatter
from contextlib import asynccontextmanager
from database import init_database

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    yield


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

class ImportResponse(BaseModel):
    added_count: int
    duplicate_count: int

class StatisticsResponse(BaseModel):
    month: int | None
    year: int | None
    income: float | None
    expense: float | None   

class TransactionOut(BaseModel):
    id: int
    date: datetime
    amount: float
    transaction_type: Literal["income", "expense"]
    description: str | None
    counterparty: str | None
    balance: float | None
    to_exclude: bool
    note: str | None

class ExclusionUpdate(BaseModel):
    to_exclude: bool
    note: str | None = Field(default=None, examples=['Помилковий переказ'])

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    errors = [
        {"field": ".".join(str(p) for p in err["loc"][1:]), "type": err["type"]}
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid request parameters", "errors": errors},
    )

@app.post("/imports", response_model=ImportResponse)
def import_statement(file: UploadFile, source: str ='mono'):
    try:
        importer = choose_importer(file.filename, source)
        transactions = importer(file.file)
        added_count, duplicate_count = add_transactions_automatically(transactions)
        return ImportResponse(added_count=added_count, duplicate_count=duplicate_count)
    except (ValueError, KeyError, InvalidOperation) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/transactions", response_model=list[TransactionOut])
def get_transactions(year: int | None = None, month: int | None = None, 
                     transaction_type: Literal["income", "expense"] | None = None):
    try:
        df = view_transactions(year=year, month=month, transaction_type=transaction_type)
        df = df.astype(object).where(df.notna(), None)
        return df.to_dict(orient='records')
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/transactions/export")
def export_transactions(year: int | None = None, month: int | None = None, 
                        transaction_type: Literal["income", "expense"] | None = None):
    try:
        df = view_transactions(year=year, month=month, transaction_type=transaction_type)
        if month is None and year:
            filename = f"transactions_{year}.xlsx"
            period = f"{year}"
        elif not month and not year:
            filename = "all_transactions.xlsx"
            period = ""
        else:
            filename = f"transactions_{year}_{month:02d}.xlsx"
            period = f"{month:02d}.{year}"

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if df.empty:
        raise HTTPException(status_code=404, detail="No transactions for this period")

    formatter = get_excel_formatter(bank='mono')
    content = formatter(df, period=period)
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

@app.get("/statistics", response_model=StatisticsResponse)
def fetch_statistics(year: int | None = None, month: int | None = None):
    try:
        income, expense = get_statistics(month=month, year=year)
        return StatisticsResponse(month=month, year=year, income=income, expense=expense)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.patch('/transactions/{transaction_id}/exclusion')
def set_exclusion(transaction_id: int, data: ExclusionUpdate):
    try:
        set_transaction_exclusion(transaction_id=transaction_id, note=data.note, to_exclude=data.to_exclude)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"id": transaction_id, "to_exclude": data.to_exclude, "note": data.note}