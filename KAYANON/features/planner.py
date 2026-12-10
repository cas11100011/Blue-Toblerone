from datetime import date, datetime, timedelta

from storage import DATA
from helpers import (
    header,
    ask_int,
    ask_str,
    ask_choice,
    ask_date,
    ask_time,
    pick,
    bar,
    save_and_pause,
)

CAL_TYPES = ["Class", "Event", "Exam", "Deadline", "Other"]


def sorted_cal():
    return sorted(DATA["calendar"], key=lambda c: (c["date"], c["time"]))


def cal_label(c):
    mark = "x" if c["done"] else " "
    return f"[{mark}] {c['date']} {c['time'] or '--:--'}  {c['type']:<9}{c['title']}"


def calendar_menu():
    while True:
        header("Calendar Management")
        print(
            "  [1] Add item\n  [2] View calendar\n  [3] Edit item\n  [4] Delete item\n  [0] Back"
        )
        c = ask_int("Choose: ", 0, 4)
        if c == 0:
            return
        if c == 1:
            title = ask_str("Title: ")
            ctype = ask_choice("Type: ", CAL_TYPES)
            d = ask_date("Date")
            t = ask_time("Time", allow_empty=True)
            DATA["calendar"].append(
                {"title": title, "type": ctype, "date": d, "time": t, "done": False}
            )
            print("  Added!")
        elif c == 2:
            items = sorted_cal()
            print()
            for it in items:
                print("  " + cal_label(it))
            if not items:
                print("  Calendar is empty.")
        elif c == 3:
            item = pick(sorted_cal(), cal_label)
            if item:
                field = ask_choice(
                    "Edit which field? ", ["Title", "Type", "Date", "Time"]
                )
                if field == "Title":
                    item["title"] = ask_str("New title: ")
                elif field == "Type":
                    item["type"] = ask_choice("New type: ", CAL_TYPES)
                elif field == "Date":
                    item["date"] = ask_date("New date")
                else:
                    item["time"] = ask_time("New time", allow_empty=True)
                print("  Updated!")
        elif c == 4:
            item = pick(sorted_cal(), cal_label, "Delete #")
            if item:
                DATA["calendar"].remove(item)
                print("  Deleted.")
        save_and_pause()


def project_progress(p):
    if not p["tasks"]:
        return 0
    return sum(t["done"] for t in p["tasks"]) / len(p["tasks"]) * 100


def project_menu():
    while True:
        header("Project Itinerary")
        print(
            "  [1] Create project\n  [2] Add task to a project\n  [3] View project itinerary"
        )
        print("  [4] Delete project\n  [0] Back")
        c = ask_int("Choose: ", 0, 4)
        if c == 0:
            return
        if c == 1:
            name = ask_str("Project name: ")
            deadline = ask_date("Final deadline")
            DATA["projects"].append({"name": name, "deadline": deadline, "tasks": []})
            print("  Project created!")
        elif c == 2:
            p = pick(DATA["projects"], lambda p: p["name"], "Project #")
            if p:
                title = ask_str("Task: ")
                dl = ask_date("Task deadline")
                p["tasks"].append({"title": title, "deadline": dl, "done": False})
                print("  Task added!")
        elif c == 3:
            p = pick(
                DATA["projects"],
                lambda p: f"{p['name']} (due {p['deadline']})",
                "Project #",
            )
            if p:
                pct = project_progress(p)
                print(f"\n  {p['name']} - due {p['deadline']}")
                print(f"  Progress: {bar(pct)} {pct:.0f}%\n")
                for t in sorted(p["tasks"], key=lambda t: t["deadline"]):
                    print(
                        f"  [{'x' if t['done'] else ' '}] {t['deadline']}  {t['title']}"
                    )
                if not p["tasks"]:
                    print("  No tasks yet.")
        elif c == 4:
            p = pick(DATA["projects"], lambda p: p["name"], "Delete #")
            if p:
                DATA["projects"].remove(p)
                print("  Deleted.")
        save_and_pause()


def event_menu():
    while True:
        header("Event Itinerary")
        print(
            "  [1] Create event\n  [2] Add activity to an event\n  [3] View event itinerary"
        )
        print("  [4] Delete event\n  [0] Back")
        c = ask_int("Choose: ", 0, 4)
        if c == 0:
            return
        if c == 1:
            name = ask_str("Event name (seminar, org event, etc.): ")
            d = ask_date("Event date")
            DATA["events"].append({"name": name, "date": d, "activities": []})
            print("  Event created!")
        elif c == 2:
            e = pick(DATA["events"], lambda e: f"{e['name']} ({e['date']})", "Event #")
            if e:
                t = ask_time("Activity start time")
                title = ask_str("Activity: ")
                e["activities"].append({"time": t, "title": title, "done": False})
                e["activities"].sort(key=lambda a: a["time"])
                print("  Activity added!")
        elif c == 3:
            e = pick(DATA["events"], lambda e: f"{e['name']} ({e['date']})", "Event #")
            if e:
                print(f"\n  {e['name']} - {e['date']}\n")
                for a in e["activities"]:
                    print(f"  [{'x' if a['done'] else ' '}] {a['time']}  {a['title']}")
                if not e["activities"]:
                    print("  No activities yet.")
        elif c == 4:
            e = pick(DATA["events"], lambda e: e["name"], "Delete #")
            if e:
                DATA["events"].remove(e)
                print("  Deleted.")
        save_and_pause()


def progress_menu():
    while True:
        header("Progress Tracking")
        print("  [1] Mark a project task as done\n  [2] Mark an event activity as done")
        print("  [3] Mark a calendar item as done\n  [4] Overview\n  [0] Back")
        c = ask_int("Choose: ", 0, 4)
        if c == 0:
            return
        if c == 1:
            tasks = [
                (p, t) for p in DATA["projects"] for t in p["tasks"] if not t["done"]
            ]
            sel = pick(
                tasks,
                lambda x: f"{x[0]['name']}: {x[1]['title']} (due {x[1]['deadline']})",
            )
            if sel:
                sel[1]["done"] = True
                print("  Marked as done!")
        elif c == 2:
            acts = [
                (e, a) for e in DATA["events"] for a in e["activities"] if not a["done"]
            ]
            sel = pick(
                acts, lambda x: f"{x[0]['name']}: {x[1]['time']} {x[1]['title']}"
            )
            if sel:
                sel[1]["done"] = True
                print("  Marked as done!")
        elif c == 3:
            items = [i for i in sorted_cal() if not i["done"]]
            sel = pick(items, cal_label)
            if sel:
                sel["done"] = True
                print("  Marked as done!")
        elif c == 4:
            print()
            if not DATA["projects"]:
                print("  No projects yet.")
            for p in DATA["projects"]:
                pct = project_progress(p)
                print(f"  {p['name']:<22}{bar(pct)} {pct:.0f}%")
            cal_done = sum(i["done"] for i in DATA["calendar"])
            print(f"\n  Calendar items completed: {cal_done}/{len(DATA['calendar'])}")
        save_and_pause()


def get_reminders(days=3):
    today = date.today()
    limit = today + timedelta(days=days)
    out = []

    def check(d_str, text):
        d = datetime.strptime(d_str, "%Y-%m-%d").date()
        if d < today:
            out.append((d, f"OVERDUE: {text} (was {d_str})"))
        elif d <= limit:
            when = "TODAY" if d == today else d_str
            out.append((d, f"{when}: {text}"))

    for c in DATA["calendar"]:
        if not c["done"]:
            check(c["date"], f"{c['type']} - {c['title']} {c['time']}".strip())
    for p in DATA["projects"]:
        for t in p["tasks"]:
            if not t["done"]:
                check(t["deadline"], f"Task '{t['title']}' ({p['name']})")
    for e in DATA["events"]:
        for a in e["activities"]:
            if not a["done"]:
                check(e["date"], f"{e['name']} - {a['time']} {a['title']}")
    return [text for _, text in sorted(out, key=lambda x: x[0])]


def reminders_view():
    header("Notifications & Reminders")
    reminders = get_reminders(days=7)
    print("  Upcoming in the next 7 days (and overdue):\n")
    for r in reminders:
        print("  * " + r)
    if not reminders:
        print("  You're all caught up!")


def planner_menu():
    while True:
        header("Calendar & Project / Event Itinerary")
        print("  [1] Calendar\n  [2] Project itinerary\n  [3] Event itinerary")
        print("  [4] Progress tracking\n  [5] Notifications & reminders\n  [0] Back")
        c = ask_int("Choose: ", 0, 5)
        if c == 0:
            return
        if c == 5:
            reminders_view()
            save_and_pause()
        else:
            {1: calendar_menu, 2: project_menu, 3: event_menu, 4: progress_menu}[c]()
