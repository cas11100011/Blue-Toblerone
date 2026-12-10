from datetime import date, datetime

from storage import save_data


def ask_str(prompt, allow_empty=False):
    while True:
        val = input(prompt).strip()
        if val or allow_empty:
            return val
        print("  Please enter something.")


def ask_float(prompt, lo=None, hi=None, default=None):
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            val = float(raw)
        except ValueError:
            print("  Please enter a valid number.")
            continue
        if (lo is not None and val < lo) or (hi is not None and val > hi):
            print("  Value out of range.")
            continue
        return val


def ask_int(prompt, lo=None, hi=None, default=None):
    return int(ask_float(prompt, lo, hi, default))


def ask_yes_no(prompt):
    return input(prompt).strip().lower().startswith("y")


def ask_choice(prompt, options):
    for i, opt in enumerate(options, 1):
        print(f"  [{i}] {opt}")
    return options[ask_int(prompt, 1, len(options)) - 1]


def ask_date(prompt, allow_today=False):
    hint = " (YYYY-MM-DD" + (", Enter = today)" if allow_today else ")")
    while True:
        raw = input(prompt + hint + ": ").strip()
        if raw == "" and allow_today:
            return str(date.today())
        try:
            return str(datetime.strptime(raw, "%Y-%m-%d").date())
        except ValueError:
            print("  Use the format YYYY-MM-DD, e.g. 2026-12-05.")


def ask_time(prompt, allow_empty=False):
    while True:
        raw = input(prompt + " (HH:MM, 24-hour): ").strip()
        if raw == "" and allow_empty:
            return ""
        try:
            return datetime.strptime(raw, "%H:%M").strftime("%H:%M")
        except ValueError:
            print("  Use the format HH:MM, e.g. 23:30 or 06:15.")


def pick(items, label_fn, prompt="Choose #"):
    if not items:
        print("  Nothing here yet.")
        return None
    for i, it in enumerate(items, 1):
        print(f"  [{i}] {label_fn(it)}")
    n = ask_int(f"{prompt} (0 to cancel): ", 0, len(items))
    return items[n - 1] if n else None


def header(title):
    print("\n" + "=" * 52)
    print(f"  {title}")
    print("=" * 52)


def save_and_pause():
    save_data()
    input("\nPress Enter to continue...")


def bar(pct, width=20):
    filled = int(max(0, min(pct, 100)) / 100 * width)
    return "█" * filled + "░" * (width - filled)


def show_pie(title, data, interactive=False):
    total = sum(data.values())
    print(f"\n  {title}")
    if total <= 0:
        print("  No data yet.")
        return
    for label, val in sorted(data.items(), key=lambda x: -x[1]):
        pct = val / total * 100
        print(f"  {label:<16}{bar(pct):<22}{pct:5.1f}%  ({val:.1f} hrs)")
    if interactive:
        try:
            import matplotlib.pyplot as plt
        except ImportError:
            return
        if ask_yes_no("\n  Open graphical pie chart? (y/n): "):
            plt.figure()
            plt.pie(list(data.values()), labels=list(data.keys()), autopct="%1.1f%%")
            plt.title(title)
            plt.show()
