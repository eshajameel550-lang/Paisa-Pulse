from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from app.logic import ALLOWED_CATEGORIES, analyze_budget, create_expense

app = FastAPI(title="PaisaPulse API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path(__file__).resolve().parent / "static"


class ExpenseInput(BaseModel):
    title: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    category: str = Field(default="Other")
    split_with: int = Field(default=1, ge=1)


class BudgetRequest(BaseModel):
    monthly_budget: float = Field(..., ge=0)
    expenses: List[ExpenseInput] = Field(default_factory=list)


@app.get("/", response_class=HTMLResponse)
def serve_home():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return HTMLResponse(content=index_file.read_text(encoding="utf-8"))
    return HTMLResponse(
        content="<h1>PaisaPulse</h1><p>backend/app/static/index.html not found</p>",
        status_code=404,
    )


@app.get("/health")
def health_check():
    return {"status": "ok", "app": "PaisaPulse", "allowed_categories": ALLOWED_CATEGORIES}


@app.post("/api/analyze")
def analyze_endpoint(payload: BudgetRequest):
    try:
        processed_expenses = [
            create_expense(
                title=item.title,
                amount=item.amount,
                category=item.category,
                split_with=item.split_with,
            )
            for item in payload.expenses
        ]
        summary = analyze_budget(
            monthly_budget=payload.monthly_budget,
            expenses=processed_expenses,
        )
        return {
            "expenses": processed_expenses,
            "summary": summary,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/{file_path:path}")
def serve_static_files(file_path: str):
    target = (STATIC_DIR / file_path).resolve()
    if target.is_file() and str(target).startswith(str(STATIC_DIR.resolve())):
        return FileResponse(target)
    raise HTTPException(status_code=404, detail="Not Found")