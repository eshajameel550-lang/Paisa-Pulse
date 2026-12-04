from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.logic import ALLOWED_CATEGORIES, analyze_budget, create_expense

app = FastAPI(title="PaisaPulse API", version="1.0.0")

# Allow frontend (local or Vercel) to call this API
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


def _find_frontend_dir() -> Path:
    search_roots = [
        Path(__file__).resolve().parent,
        Path(__file__).resolve().parents[1] if len(Path(__file__).resolve().parents) > 1 else Path("."),
        Path(__file__).resolve().parents[2] if len(Path(__file__).resolve().parents) > 2 else Path("."),
        Path.cwd(),
        Path("/var/task"),
    ]
    for root in search_roots:
        if (root / "frontend" / "index.html").exists():
            return (root / "frontend").resolve()
        if (root / "index.html").exists():
            return root.resolve()
        if root.exists():
            for match in root.rglob("index.html"):
                if "node_modules" not in match.parts and ".venv" not in match.parts:
                    return match.parent.resolve()
    return (Path(__file__).resolve().parent / "frontend").resolve()


RESOLVED_FRONTEND = _find_frontend_dir()

if (RESOLVED_FRONTEND / "assets").exists():
    app.mount("/assets", StaticFiles(directory=RESOLVED_FRONTEND / "assets"), name="assets")


@app.get("/")
def serve_home():
    index_file = RESOLVED_FRONTEND / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"error": "index.html not found", "checked": str(RESOLVED_FRONTEND)}


@app.get("/{file_path:path}")
def serve_frontend_files(file_path: str):
    target = (RESOLVED_FRONTEND / file_path).resolve()
    if target.is_file() and str(target).startswith(str(RESOLVED_FRONTEND.resolve())):
        return FileResponse(target)
    index_file = RESOLVED_FRONTEND / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    raise HTTPException(status_code=404, detail="Not Found")