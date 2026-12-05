# PaisaPulse — Smart Expense & Budget Splitter

**PaisaPulse** is a full-stack budgeting and expense-splitting web application built with a **Python FastAPI** backend and a clean frontend served directly from the backend, deployed live on **Vercel** at [`paisapulse-pk.vercel.app`](https://paisapulse-pk.vercel.app).

---

## Overview

Managing monthly budgets and splitting shared expenses quickly gets messy when tools feel bloated. PaisaPulse focuses on clarity and speed:
- Set and update a **Monthly Budget** cap and monitor **Spending Progress** in real time.
- Add expenses with a **Title**, **Amount**, **Category**, and **Split With** count to calculate per-person shares smoothly.
- Track overall budget utilization at a glance with a clean, responsive interface.

---

## What Changed & What We Learned Along the Way

Building and shipping this project wasn't just writing features—it involved real debugging, deployment adjustments, and stepping back to strengthen core fundamentals:

- **Static Routing & Vercel Deployment Fix:** Consolidated frontend assets under `backend/app/static/` and aligned FastAPI static serving so production builds on Vercel render cleanly without routing mismatches.
- **Clean Production Domain Setup:** Updated the Vercel project and configured a clean production domain (`paisapulse-pk.vercel.app`) for sharing and live demos.
- **Short Break & Revisiting Fundamentals:** Took a brief two-day break while attending classes and absorbing concepts, then came back to apply core programming fundamentals—such as rules, conditional statements, and clean logic flow—directly into the workflow.

---

## Tech Stack

- **Backend:** Python, FastAPI
- **Frontend:** HTML, CSS, JavaScript (served via `backend/app/static/`)
- **Version Control & Hosting:** Git, GitHub, Vercel

---

## Project Structure

```text
PaisaPulse/
├── backend/
│   └── app/
│       ├── logic.py          # Core budgeting & split calculation logic
│       └── static/           # Frontend HTML, CSS, and JS files
├── README.md
└── vercel.json