import time
from datetime import date, datetime, timedelta

from storage import DATA, save_data
from helpers import (
    header,
    ask_int,
    ask_float,
    ask_str,
    ask_choice,
    show_pie,
    save_and_pause,
)
from features.alarm import play_alarm, ringtone_menu


def run_phase(minutes, label):
    total = max(1, int(round(minutes * 60)))
    remaining = total
    while remaining > 0:
        try:
            while remaining > 0:
                m, s = divmod(remaining, 60)
                print(
                    f"\r  {label}: {m:02d}:{s:02d} remaining  (Ctrl+C to pause)   ",
                    end="",
                    flush=True,
                )
                time.sleep(1)
                remaining -= 1
        except KeyboardInterrupt:
            print("\n\n  -- Paused --")
            action = ask_choice(
                "What now? ", ["Resume", "Reset this phase", "Stop session"]
            )
            if action == "Reset this phase":
                remaining = total
            elif action == "Stop session":
                return False
    print(f"\r  {label}: 00:00 - done!                                 ")
    return True


def choose_course():
    print("\n  Which course are you studying for?")
    options = DATA["courses"] + ["+ Add a new course"]
    choice = ask_choice("Choose: ", options)
    if choice == "+ Add a new course":
        name = ask_str("Course name: ")
        if name not in DATA["courses"]:
            DATA["courses"].append(name)
        return name
    return choice


def start_timer():
    header("Set Timer")
    course = choose_course()
    print("  Tip: use 0.1 minutes to test quickly.\n")
    focus = ask_float("Focus length in minutes [25]: ", 0.05, default=25)
    brk = ask_float("Break length in minutes [5]: ", 0.05, default=5)
    input("\nPress Enter to start...\n")
    if run_phase(focus, "FOCUS"):
        DATA["study_sessions"].append(
            {"date": str(date.today()), "course": course, "focus_min": focus}
        )
        save_data()
        print("  Session recorded!")
        play_alarm()
        print("\n  Break starts automatically.\n")
        if run_phase(brk, "BREAK"):
            play_alarm()
            print("  Break over. Great work!")
    else:
        print("  Session stopped (not recorded since it wasn't completed).")


def weekly_study_data():
    start = date.today() - timedelta(days=6)
    totals = {}
    for s in DATA["study_sessions"]:
        if datetime.strptime(s["date"], "%Y-%m-%d").date() >= start:
            totals[s["course"]] = totals.get(s["course"], 0) + s["focus_min"] / 60
    return totals


def pomodoro_menu():
    while True:
        header("Pomodoro Timer & Study Logs")
        print(
            "  [1] Start timer\n  [2] Alarm ringtones\n  [3] Study progress (weekly pie chart)"
        )
        print("  [4] Session history\n  [0] Back")
        c = ask_int("Choose: ", 0, 4)
        if c == 0:
            return
        if c == 1:
            start_timer()
        elif c == 2:
            ringtone_menu()
        elif c == 3:
            show_pie(
                "Study hours by course (last 7 days)",
                weekly_study_data(),
                interactive=True,
            )
        elif c == 4:
            sessions = DATA["study_sessions"][-15:]
            if not sessions:
                print("  No sessions yet.")
            for s in reversed(sessions):
                print(f"  {s['date']}  {s['course']:<20}{s['focus_min']:.1f} min")
        save_and_pause()
