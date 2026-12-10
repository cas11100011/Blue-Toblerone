import sys

from storage import DATA_FILE, load_data, save_data
from helpers import ask_int
from features.dashboard import show_home
from features.pomodoro import pomodoro_menu
from features.planner import planner_menu
from features.budget import budget_menu
from features.wellness import wellness_menu


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    load_data()
    menu = {1: pomodoro_menu, 2: planner_menu, 3: budget_menu, 4: wellness_menu}
    try:
        while True:
            show_home()
            print("\n" + "-" * 52)
            print("  [1] Pomodoro Timer & Study Logs")
            print("  [2] Calendar & Project / Event Itinerary")
            print("  [3] Budget Tracker")
            print("  [4] Sleep & Burnout Tracker")
            print("  [0] Exit")
            print("-" * 52)
            choice = ask_int("Choose an option: ", 0, 4)
            if choice == 0:
                break
            menu[choice]()
    except (KeyboardInterrupt, EOFError):
        pass
    save_data()
    print("\nGoodbye! Your data was saved to " + DATA_FILE)


if __name__ == "__main__":
    main()
