# AI SQL Query Generator & Data Explorer

Full-stack web application that converts natural language business questions into SQL, runs them on SQLite, and visualizes the results as tables and charts.

## Project Structure

```text
backend/
frontend/
database/
```

## Backend

```bash
cd C:\Users\shukl\OneDrive\Desktop\SQL_easy
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

The API runs on `http://localhost:8000` and seeds `database/app.db` automatically on startup.

Quick start on Windows:

```bash
run-backend.bat
```

Optional AI support:

- `OPENAI_API_KEY`
- `GEMINI_API_KEY`

If no API key is present, the backend uses rule-based SQL template generation.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://localhost:5173`.

Quick start on Windows:

```bash
run-frontend.bat
```

To launch both in separate terminal windows:

```bash
start-app.bat
```

To point the frontend at a different backend URL, copy `.env.example` to `.env` and change `VITE_API_BASE_URL`.

## Example Questions

- `Top 5 customers by spending`
- `Total revenue by product`
- `Orders per city`
- `Most popular product`
- `Revenue by payment method`
- `What were the top selling products last month?`
