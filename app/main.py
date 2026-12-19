"""API de controle de gastos — FastAPI + SQLite."""
import datetime

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .database import get_connection, init_db

app = FastAPI(title="Controle de Gastos")
app.mount("/static", StaticFiles(directory="static"), name="static")

init_db()


class ExpenseIn(BaseModel):
    description: str = Field(min_length=1, examples=["mercado"])
    category: str = Field(min_length=1, examples=["Mercado"])
    amount: float = Field(gt=0, examples=[56.00])
    date: datetime.date = Field(default_factory=datetime.date.today)


class ExpenseOut(ExpenseIn):
    id: int


@app.get("/")
def dashboard():
    return FileResponse("static/index.html")


@app.get("/expenses", response_model=list[ExpenseOut])
def list_expenses():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM expenses ORDER BY date DESC, id DESC").fetchall()
    return [dict(row) for row in rows]


@app.post("/expenses", response_model=ExpenseOut, status_code=201)
def create_expense(expense: ExpenseIn):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO expenses (description, category, amount, date) VALUES (?, ?, ?, ?)",
            (expense.description, expense.category, expense.amount, expense.date.isoformat()),
        )
        expense_id = cursor.lastrowid
    return {**expense.model_dump(), "id": expense_id}


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Gasto não encontrado")


@app.get("/expenses/summary")
def summary():
    with get_connection() as conn:
        total = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses"
        ).fetchone()["total"]
        by_category = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses "
            "GROUP BY category ORDER BY total DESC"
        ).fetchall()
    return {"total": total, "by_category": [dict(row) for row in by_category]}
