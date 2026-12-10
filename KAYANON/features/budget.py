from datetime import date

from storage import DATA
from helpers import (
    header,
    ask_int,
    ask_float,
    ask_str,
    ask_choice,
    pick,
    bar,
    save_and_pause,
)

EXP_CATS = ["Food", "Transport", "School", "Bills", "Leisure", "Other"]


def budget_totals():
    b = DATA["budget"]
    spent = sum(e["amount"] for e in b["expenses"])
    return b["allowance"], spent, b["allowance"] - spent


def budget_menu():
    while True:
        header("Budget Tracker")
        print("  [1] Set / add allowance\n  [2] Add expense\n  [3] Budget monitoring")
        print("  [4] View expenses\n  [5] Delete an expense\n  [0] Back")
        c = ask_int("Choose: ", 0, 5)
        if c == 0:
            return
        b = DATA["budget"]
        if c == 1:
            mode = ask_choice(
                "Do you want to: ",
                ["Set a new allowance (replace)", "Add to current allowance"],
            )
            amt = ask_float("Amount (PHP): ", 0)
            b["allowance"] = amt if mode.startswith("Set") else b["allowance"] + amt
            print(f"  Allowance is now PHP {b['allowance']:.2f}")
        elif c == 2:
            cat = ask_choice("Category: ", EXP_CATS)
            amt = ask_float("Amount (PHP): ", 0.01)
            note = ask_str("Note (optional): ", allow_empty=True)
            b["expenses"].append(
                {
                    "date": str(date.today()),
                    "category": cat,
                    "amount": amt,
                    "note": note,
                }
            )
            print("  Expense saved!")
        elif c == 3:
            allowance, spent, remaining = budget_totals()
            pct = spent / allowance * 100 if allowance else 0
            print(f"\n  Allowance: PHP {allowance:.2f}")
            print(f"  Spent:     PHP {spent:.2f}")
            print(f"  Remaining: PHP {remaining:.2f}")
            print(f"  Used:      {bar(pct)} {pct:.0f}%")
            if allowance and pct >= 80:
                print("  Heads up: you've used most of your budget!")
            cats = {}
            for e in b["expenses"]:
                cats[e["category"]] = cats.get(e["category"], 0) + e["amount"]
            if cats:
                print("\n  Spending by category:")
                for k, v in sorted(cats.items(), key=lambda x: -x[1]):
                    print(f"    {k:<12}PHP {v:.2f}")
        elif c == 4:
            if not b["expenses"]:
                print("  No expenses yet.")
            for e in reversed(b["expenses"][-20:]):
                print(
                    f"  {e['date']}  PHP {e['amount']:<9.2f}{e['category']:<11}{e['note']}"
                )
        elif c == 5:
            e = pick(
                b["expenses"],
                lambda e: f"{e['date']} PHP {e['amount']:.2f} {e['category']}",
                "Delete #",
            )
            if e:
                b["expenses"].remove(e)
                print("  Deleted.")
        save_and_pause()
