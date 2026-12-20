"""API de controle de gastos — FastAPI + SQLite."""
import datetime
import re

from fastapi import FastAPI, HTTPException, Query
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


def month_range(month: str | None) -> tuple[str, str] | None:
    """Converte '2026-12' no intervalo [2026-12-01, 2027-01-01).

    Filtrar por intervalo (em vez de strftime na coluna) é o padrão que
    continua rápido quando a tabela cresce, porque usa índice na data.
    """
    if month is None:
        return None
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise HTTPException(status_code=422, detail="month deve ser YYYY-MM, ex.: 2026-12")
    year, mon = int(month[:4]), int(month[5:])
    start = datetime.date(year, mon, 1)
    end = datetime.date(year + (mon == 12), mon % 12 + 1, 1)
    return start.isoformat(), end.isoformat()


@app.get("/expenses", response_model=list[ExpenseOut])
def list_expenses(month: str | None = Query(default=None, examples=["2026-12"])):
    rng = month_range(month)
    with get_connection() as conn:
        if rng:
            rows = conn.execute(
                "SELECT * FROM expenses WHERE date >= ? AND date < ? ORDER BY date DESC, id DESC",
                rng,
            ).fetchall()
        else:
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
def summary(month: str | None = Query(default=None, examples=["2026-12"])):
    rng = month_range(month)
    where, params = ("WHERE date >= ? AND date < ?", rng) if rng else ("", ())
    with get_connection() as conn:
        total = conn.execute(
            f"SELECT COALESCE(SUM(amount), 0) AS total FROM expenses {where}", params
        ).fetchone()["total"]
        by_category = conn.execute(
            f"SELECT category, SUM(amount) AS total FROM expenses {where} "
            "GROUP BY category ORDER BY total DESC",
            params,
        ).fetchall()
    return {"month": month, "total": total, "by_category": [dict(row) for row in by_category]}
