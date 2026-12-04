const API_BASE_URL = "http://127.0.0.1:8000";
const ALLOWED_CATEGORIES = ["Food", "Travel", "Bills", "Study", "Shopping", "Other"];

const expenseForm = document.getElementById("expenseForm");
const monthlyBudgetInput = document.getElementById("monthlyBudget");
const recalculateBtn = document.getElementById("recalculateBtn");
const clearAllBtn = document.getElementById("clearAllBtn");
const expensesTableBody = document.getElementById("expensesTableBody");
const uniqueCategoriesEl = document.getElementById("uniqueCategories");
const statusBadge = document.getElementById("statusBadge");
const modeIndicator = document.getElementById("modeIndicator");
const formFeedback = document.getElementById("formFeedback");

const totalSpentEl = document.getElementById("totalSpent");
const remainingBudgetEl = document.getElementById("remainingBudget");
const spentPercentageEl = document.getElementById("spentPercentage");
const totalItemsEl = document.getElementById("totalItems");
const meterPercentText = document.getElementById("meterPercentText");
const budgetProgressBar = document.getElementById("budgetProgressBar");

let expenses = [];

function formatTitle(rawTitle) {
  return rawTitle
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}

function setFeedback(message, isError = false) {
  if (!formFeedback) return;
  formFeedback.textContent = message;
  formFeedback.classList.toggle("error", isError);
}

function calculateBudgetLocal(budget, rawExpenses) {
  const processed = rawExpenses.map((item) => {
    const cleanTitle = formatTitle(item.title || "");
    const cleanCat = ALLOWED_CATEGORIES.includes(item.category) ? item.category : "Other";
    const split = Math.max(1, parseInt(item.split_with, 10) || 1);
    const amount = Math.max(0.01, Number(item.amount) || 0.01);

    return {
      title: cleanTitle,
      amount: Number(amount.toFixed(2)),
      category: cleanCat,
      split_with: split,
      per_person_share: Number((amount / split).toFixed(2)),
    };
  });

  const totalSpent = Number(
    processed.reduce((sum, item) => sum + item.amount, 0).toFixed(2)
  );
  const remainingBudget = Number((budget - totalSpent).toFixed(2));
  const spentPercentage =
    budget > 0 ? Number(((totalSpent / budget) * 100).toFixed(1)) : 0.0;

  let status = "On Track";
  if (totalSpent > budget) {
    status = "Over Budget";
  } else if (spentPercentage >= 80 && remainingBudget >= 0) {
    status = "Near Limit (Warning)";
  }

  const uniqueCategories = [...new Set(processed.map((i) => i.category))].sort();

  return {
    expenses: processed,
    summary: {
      monthly_budget: Number(budget.toFixed(2)),
      total_spent: totalSpent,
      remaining_budget: remainingBudget,
      spent_percentage: spentPercentage,
      total_items: processed.length,
      unique_categories: uniqueCategories,
      status,
    },
  };
}

async function syncAndRender() {
  const budget = Math.max(0, parseFloat(monthlyBudgetInput.value) || 0);
  const localResult = calculateBudgetLocal(budget, expenses);

  expenses = localResult.expenses;
  renderUI(localResult.summary, localResult.expenses);

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 1400);

    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        monthly_budget: budget,
        expenses: expenses,
      }),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (!response.ok) throw new Error("Backend error");
    const apiData = await response.json();

    if (apiData && apiData.summary && Array.isArray(apiData.expenses)) {
      expenses = apiData.expenses;
      modeIndicator.textContent = "API Synced";
      renderUI(apiData.summary, apiData.expenses);
    }
  } catch {
    modeIndicator.textContent = "Local Engine Active";
  }
}

function renderUI(summary, items) {
  totalSpentEl.textContent = summary.total_spent.toFixed(2);
  remainingBudgetEl.textContent = summary.remaining_budget.toFixed(2);
  spentPercentageEl.textContent = `${summary.spent_percentage.toFixed(1)}%`;
  totalItemsEl.textContent = summary.total_items;

  if (meterPercentText) {
    meterPercentText.textContent = `${summary.spent_percentage.toFixed(1)}%`;
  }

  if (budgetProgressBar) {
    const clampedWidth = Math.min(Math.max(summary.spent_percentage, 0), 100);
    budgetProgressBar.style.width = `${clampedWidth}%`;

    if (summary.status === "Over Budget") {
      budgetProgressBar.style.background = "linear-gradient(90deg, #ef4444, #f87171)";
    } else if (summary.status.includes("Warning")) {
      budgetProgressBar.style.background = "linear-gradient(90deg, #f59e0b, #fbbf24)";
    } else {
      budgetProgressBar.style.background = "linear-gradient(90deg, #0040ff, #00b0ff)";
    }
  }

  statusBadge.textContent = summary.status;
  statusBadge.className = "status-pill";
  if (summary.status === "Over Budget") {
    statusBadge.classList.add("status-danger");
  } else if (summary.status.includes("Warning")) {
    statusBadge.classList.add("status-warn");
  } else {
    statusBadge.classList.add("status-ok");
  }

  if (!summary.unique_categories || summary.unique_categories.length === 0) {
    uniqueCategoriesEl.innerHTML = `<span class="muted">No categories yet</span>`;
  } else {
    uniqueCategoriesEl.innerHTML = summary.unique_categories
      .map((cat) => `<span class="category-tag">${cat}</span>`)
      .join("");
  }

  if (!items || items.length === 0) {
    expensesTableBody.innerHTML = `
      <tr>
        <td colspan="6" class="empty-row">No expenses added yet. Add an item above to start.</td>
      </tr>
    `;
    return;
  }

  expensesTableBody.innerHTML = items
    .map(
      (item, index) => `
      <tr>
        <td><strong>${item.title}</strong></td>
        <td><span class="category-tag">${item.category}</span></td>
        <td>${item.amount.toFixed(2)}</td>
        <td>${item.split_with} ${item.split_with === 1 ? "person" : "people"}</td>
        <td><strong>${item.per_person_share.toFixed(2)}</strong></td>
        <td>
          <button type="button" class="remove-btn" data-index="${index}">Remove</button>
        </td>
      </tr>
    `
    )
    .join("");
}

expenseForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const titleInput = document.getElementById("expenseTitle");
  const amountInput = document.getElementById("expenseAmount");
  const categoryInput = document.getElementById("expenseCategory");
  const splitInput = document.getElementById("splitWith");

  const rawTitle = titleInput.value;
  const amount = parseFloat(amountInput.value);
  const category = categoryInput.value;
  const splitWith = parseInt(splitInput.value, 10) || 1;

  if (!rawTitle.trim()) {
    setFeedback("Please enter an expense title.", true);
    return;
  }
  if (Number.isNaN(amount) || amount <= 0) {
    setFeedback("Amount must be greater than 0.", true);
    return;
  }

  expenses.push({
    title: rawTitle,
    amount,
    category,
    split_with: splitWith,
  });

  setFeedback(`Added "${formatTitle(rawTitle)}" (${amount.toFixed(2)} ÷ ${splitWith})`, false);
  expenseForm.reset();
  splitInput.value = "1";
  titleInput.focus();

  await syncAndRender();
});

expensesTableBody.addEventListener("click", async (e) => {
  if (e.target.classList.contains("remove-btn")) {
    const idx = parseInt(e.target.dataset.index, 10);
    if (!Number.isNaN(idx) && idx >= 0 && idx < expenses.length) {
      const removed = expenses[idx];
      expenses.splice(idx, 1);
      setFeedback(`Removed "${removed.title}".`, false);
      await syncAndRender();
    }
  }
});

recalculateBtn.addEventListener("click", async () => {
  setFeedback("Budget analysis refreshed.", false);
  await syncAndRender();
});

monthlyBudgetInput.addEventListener("change", syncAndRender);

clearAllBtn.addEventListener("click", async () => {
  expenses = [];
  setFeedback("All expenses cleared.", false);
  await syncAndRender();
});

syncAndRender();