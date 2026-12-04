from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.logic import ALLOWED_CATEGORIES, analyze_budget, create_expense

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title="PaisaPulse API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExpenseInput(BaseModel):
    title: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    category: str = Field(default="Other")
    split_with: int = Field(default=1, ge=1)


class BudgetRequest(BaseModel):
    monthly_budget: float = Field(..., ge=0)
    expenses: List[ExpenseInput] = Field(default_factory=list)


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


if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

    @app.get("/")
    def serve_home():
        return FileResponse(FRONTEND_DIR / "index.html")

    @app.get("/{file_path:path}")
    def serve_frontend_files(file_path: str):
        target = (FRONTEND_DIR / file_path).resolve()
        if target.is_file() and str(target).startswith(str(FRONTEND_DIR.resolve())):
            return FileResponse(target)
        return FileResponse(FRONTEND_DIR / "index.html")