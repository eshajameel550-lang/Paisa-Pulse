# PaisaPulse

**Smart Expense & Budget Splitter** built with a Python **FastAPI** backend and a clean, responsive web frontend.

PaisaPulse helps users set a monthly budget cap, track real-time spending and remaining balance, categorize expenses, split bills fairly among multiple people, and monitor budget status (`On Track`, `Near Limit (Warning)`, or `Over Budget`) with automatic local fallback support when running standalone.

---

## Key Features

- **Monthly Budget Tracking:** Set and update a monthly budget cap and watch real-time spending progress and utilization percentage.
- **Expense Logging & Bill Splitting:** Add expense items with amount, category (`Food`, `Travel`, `Bills`, `Study`, `Shopping`, `Other`), and split count to calculate per-person shares automatically.
- **Budget Health Status:** Instant visual status indicators for `On Track`, `Near Limit (Warning)`, and `Over Budget`.
- **Unique Category Chips:** Automatically highlights distinct expense categories currently in use.
- **Backend + Local Fallback Engine:** Syncs with the FastAPI `/api/analyze` endpoint and seamlessly falls back to local calculations if the backend is offline or unreachable.
- **Custom Brand Identity:** Features dedicated header branding (`frontend/assets/logo.png`) and browser tab icon (`frontend/assets/favicon.png`).

---

## Tech Stack

- **Backend:** Python, FastAPI
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (`Plus Jakarta Sans` typography)
- **Deployment:** GitHub + Vercel (`vercel.json`)

---

## Project Structure

```text
paisapulse/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── logic.py
│   │   └── main.py
│   └── requirements.txt
├── frontend/
│   ├── assets/
│   │   ├── favicon.png
│   │   └── logo.png
│   ├── index.html
│   ├── script.js
│   └── style.css
├── .env.example
├── .gitignore
├── README.md
└── vercel.json