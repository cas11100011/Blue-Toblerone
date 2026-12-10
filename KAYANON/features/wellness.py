from datetime import date, datetime, timedelta

from storage import DATA
from helpers import (
    header,
    ask_int,
    ask_float,
    ask_str,
    ask_date,
    ask_time,
    save_and_pause,
)


def calc_duration(sleep_t, wake_t):
    s = datetime.strptime(sleep_t, "%H:%M")
    w = datetime.strptime(wake_t, "%H:%M")
    if w <= s:
        w += timedelta(days=1)
    return (w - s).total_seconds() / 3600


def recommended_sleep(age):
    if age <= 17:
        return 8, 10
    if age <= 64:
        return 7, 9
    return 7, 8


def ensure_age():
    if not DATA["profile"]["age"]:
        DATA["profile"]["age"] = ask_int(
            "Your age (used for sleep recommendations): ", 10, 100
        )
    return DATA["profile"]["age"]


def recent(logs, days=7):
    start = date.today() - timedelta(days=days - 1)
    return [l for l in logs if datetime.strptime(l["date"], "%Y-%m-%d").date() >= start]


def analysis():
    header("Sleep & Wellness Analysis (last 7 days)")
    age = ensure_age()
    lo, hi = recommended_sleep(age)
    sleeps = recent(DATA["sleep_logs"])
    checks = recent(DATA["wellness"])
    relax = recent(DATA["relax_logs"])
    points, notes = 0, []

    if sleeps:
        avg = sum(s["hours"] for s in sleeps) / len(sleeps)
        print(f"  Avg sleep: {avg:.1f} hrs  (recommended for age {age}: {lo}-{hi} hrs)")
        if avg < lo:
            points += 2
            notes.append(
                f"Sleeping {lo - avg:.1f} hrs/night below the recommended minimum."
            )
        elif avg > hi:
            notes.append(
                "Sleeping above the usual range; consider checking your sleep quality."
            )
        else:
            print("  Sleep is within the recommended range.")
    else:
        print("  No sleep logs this week.")

    if checks:
        stress = sum(c["stress"] for c in checks) / len(checks)
        burn = sum(c["burnout"] for c in checks) / len(checks)
        print(f"  Avg self-reported stress: {stress:.1f}/5   burnout: {burn:.1f}/5")
        points += 2 if stress >= 4 else (1 if stress >= 3 else 0)
        points += 2 if burn >= 4 else (1 if burn >= 3 else 0)
        if len(checks) >= 4:
            half = len(checks) // 2
            first = sum(c["stress"] for c in checks[:half]) / half
            second = sum(c["stress"] for c in checks[half:]) / (len(checks) - half)
            if second - first >= 0.7:
                points += 1
                notes.append("Your stress has been trending upward.")
    else:
        print("  No wellness check-ins this week.")

    relax_hrs = sum(r["minutes"] for r in relax) / 60
    print(f"  Relaxation time: {relax_hrs:.1f} hrs this week")
    if relax_hrs < 3:
        points += 1
        notes.append("Little time for rest/recreation this week.")

    level = "High" if points >= 5 else ("Moderate" if points >= 3 else "Low")
    print(f"\n  Burnout / stress risk: {level}")
    for n in notes:
        print("   - " + n)
    if level != "Low":
        print(
            "  Consider more rest, breaks between study sessions, and talking to someone you trust."
        )


def wellness_menu():
    while True:
        header("Sleep & Burnout Tracker")
        print(
            "  [1] Log sleep\n  [2] Log relaxation activity\n  [3] Wellness check-in (stress & burnout)"
        )
        print(
            "  [4] Sleep & wellness analysis\n  [5] Progress history\n  [6] Update my age\n  [0] Back"
        )
        c = ask_int("Choose: ", 0, 6)
        if c == 0:
            return
        today = str(date.today())
        if c == 1:
            d = ask_date("Date you woke up", allow_today=True)
            s = ask_time("Time you went to sleep")
            w = ask_time("Time you woke up")
            hrs = calc_duration(s, w)
            DATA["sleep_logs"].append(
                {"date": d, "sleep": s, "wake": w, "hours": round(hrs, 2)}
            )
            print(f"  Total sleep: {hrs:.1f} hrs. Saved!")
        elif c == 2:
            act = ask_str("Activity (e.g. gaming, walk, movie): ")
            mins = ask_float("Minutes spent: ", 1)
            DATA["relax_logs"].append({"date": today, "activity": act, "minutes": mins})
            print("  Saved!")
        elif c == 3:
            stress = ask_int("Stress level today (1 = calm, 5 = very stressed): ", 1, 5)
            burn = ask_int("Burnout level (1 = energized, 5 = exhausted): ", 1, 5)
            DATA["wellness"].append({"date": today, "stress": stress, "burnout": burn})
            print("  Check-in saved!")
        elif c == 4:
            analysis()
        elif c == 5:
            print("\n  SLEEP")
            for s in reversed(DATA["sleep_logs"][-10:]):
                print(
                    f"  {s['date']}  {s['sleep']} -> {s['wake']}  ({s['hours']:.1f} hrs)"
                )
            print("\n  RELAXATION")
            for r in reversed(DATA["relax_logs"][-10:]):
                print(f"  {r['date']}  {r['activity']:<20}{r['minutes']:.0f} min")
            print("\n  WELLNESS CHECK-INS")
            for w in reversed(DATA["wellness"][-10:]):
                print(
                    f"  {w['date']}  stress {w['stress']}/5   burnout {w['burnout']}/5"
                )
        elif c == 6:
            DATA["profile"]["age"] = ask_int("Your age: ", 10, 100)
        save_and_pause()
