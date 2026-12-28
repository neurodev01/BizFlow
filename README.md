# BizFlow

Business management and analytics tool for Ukrainian sole proprietors (ФОП).
Import a bank statement, see income and expenses by month or year, and keep
track of what counts toward your income limit.

## Features

- Import monobank CSV statements with duplicate protection (re-importing is safe)
- Transactions by year and month, filtered by income or expenses
- Income and expense totals for the selected period
- Mark a transaction as "not counted" with a note (for example, a mistaken payment that was refunded)
- Excel export with formatting
- Dark web interface
- Interface in Ukrainian

## Requirements

- Python 3.14+
- Node.js 26+ (LTS) and npm

## Setup

```
git clone https://github.com/neurodev01/BizFlow.git
cd BizFlow
```

### Backend

From the project root, create and activate a virtual environment.

Windows (PowerShell):
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:
```
python3 -m venv .venv
source .venv/bin/activate
```

Then install the dependencies:
```
python -m pip install -r requirements.txt
```

### Frontend

```
cd frontend
npm install
```

## Run

Two terminals.

Backend (project root, virtual environment active):

```
uvicorn api.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

Frontend (`frontend` folder):

```
npm run dev
```

Open http://localhost:5173

The SQLite database is created automatically on first start.

## Usage

1. Open the **Імпорт** tab and upload a monobank CSV statement.
2. Open **Транзакції**, choose a year and month, and filter by income or expenses.
3. Use **Не враховувати** on a row to exclude it from totals.
4. Use **Завантажити Excel** to download the current selection.

## Project structure

```
main.py                 FastAPI app and endpoints
transactions/           transaction models and service layer
importers/              bank statement parsers and duplicate hashing
excel_formatters/       Excel export formatting
database.py             SQLite connection and schema
repository.py           database queries
frontend/               React + Vite interface
```

## Limitations

- There is no authentication: run it locally only and do not expose it to the internet.
- Only monobank statements in UAH are supported. Currency operations and bank fees are not accounted for yet.
- Income calculations are for personal tracking and are not tax advice.

## Screenshots (demo data)

### Main page
![alt text](images_readme/image.png)

### Import page
![alt text](images_readme/image-1.png)

### Excel export 
![alt text](images_readme\image-2.png)
![alt text](images_readme/image-1.png)
