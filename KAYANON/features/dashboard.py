from datetime import date

from storage import DATA
from helpers import header, show_pie
from features.pomodoro import weekly_study_data
from features.planner import get_reminders
from features.budget import budget_totals

APP_TITLE = "KAYANON: A USeP Student Companion"


def show_home():
    header(APP_TITLE)
    print(f"  HOME - {date.today().strftime('%A, %b %d, %Y')}")

    show_pie("Study sessions this week", weekly_study_data())

    print("\n  UPCOMING (next 3 days)")
    reminders = get_reminders(days=3)
    for r in reminders[:5]:
        print("   * " + r)
    if not reminders:
        print("   Nothing due soon.")
    if len(reminders) > 5:
        print(f"   ...and {len(reminders) - 5} more")

    _, spent, remaining = budget_totals()
    print(f"\n  EXPENSES: spent PHP {spent:.2f} | remaining PHP {remaining:.2f}")

    if DATA["sleep_logs"]:
        last = DATA["sleep_logs"][-1]
        print(f"  SLEEP:    {last['hours']:.1f} hrs (on {last['date']})")
    else:
        print("  SLEEP:    no logs yet")

    if DATA["wellness"]:
        w = DATA["wellness"][-1]
        print(
            f"  WELLNESS: stress {w['stress']}/5, burnout {w['burnout']}/5 (on {w['date']})"
        )
    else:
        print("  WELLNESS: no check-ins yet")
