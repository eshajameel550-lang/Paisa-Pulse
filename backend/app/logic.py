# Fixed tuple of allowed categories
ALLOWED_CATEGORIES = ("Food", "Travel", "Bills", "Study", "Shopping", "Other")


def create_expense(title: str, amount: float, category: str, split_with: int = 1) -> dict:
    # String manipulation & variables
    clean_title = title.strip().title()
    clean_category = category.strip().title()

    if not clean_title:
        raise ValueError("Expense title cannot be empty.")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if split_with < 1:
        split_with = 1

    # Membership operator ('not in') check against Tuple
    if clean_category not in ALLOWED_CATEGORIES:
        clean_category = "Other"

    # Arithmetic operator ('/') for per-person split
    per_person_share = round(amount / split_with, 2)

    # Returning a Dictionary representing one expense
    return {
        "title": clean_title,
        "amount": round(amount, 2),
        "category": clean_category,
        "split_with": split_with,
        "per_person_share": per_person_share,
    }


def analyze_budget(monthly_budget: float, expenses: list) -> dict:
    # Arithmetic operators ('+', '-', '/', '*')
    total_spent = round(sum(item["amount"] for item in expenses), 2)
    remaining_budget = round(monthly_budget - total_spent, 2)

    if monthly_budget > 0:
        spent_percentage = round((total_spent / monthly_budget) * 100, 1)
    else:
        spent_percentage = 0.0

    # Set to extract unique categories used so far
    unique_categories = sorted(list({item["category"] for item in expenses}))

    # Comparison & Logical operators ('>', '>=', 'and') for status alert
    if total_spent > monthly_budget:
        status = "Over Budget"
    elif spent_percentage >= 80 and remaining_budget >= 0:
        status = "Near Limit (Warning)"
    else:
        status = "On Track"

    return {
        "monthly_budget": round(monthly_budget, 2),
        "total_spent": total_spent,
        "remaining_budget": remaining_budget,
        "spent_percentage": spent_percentage,
        "total_items": len(expenses),
        "unique_categories": unique_categories,
        "status": status,
    }


# Quick local test for Step 1
if __name__ == "__main__":
    my_expenses = []
    my_expenses.append(create_expense("  team lunch ", 2400, "food", split_with=3))
    my_expenses.append(create_expense("python book", 1500, "study", split_with=1))
    my_expenses.append(create_expense("ride share", 600, "travel", split_with=2))

    summary = analyze_budget(monthly_budget=5000, expenses=my_expenses)
    print("Expenses List:", my_expenses)
    print("Budget Summary:", summary)