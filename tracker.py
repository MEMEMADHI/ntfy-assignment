import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv
from gradescopeapi.classes.connection import GSConnection

load_dotenv()
TOPIC = os.getenv("NTFY_TOPIC")
CURRENT_SEMESTER = ("Fall", "2026")
MODE = sys.argv[1] if len(sys.argv) > 1 else "nag"   # "summary" or "nag"

def notify(message, title="Assignment reminder"):
    requests.post(
        f"https://ntfy.sh/{TOPIC}",
        data=message.encode("utf-8"),
        headers={"Title": title},
    )

connection = GSConnection()
connection.login(os.getenv("GS_EMAIL"), os.getenv("GS_PASSWORD"))
courses = connection.account.get_courses()
now = datetime.now().astimezone()

upcoming = []
for course_id, course in courses["student"].items():
    if (course.semester, course.year) != CURRENT_SEMESTER:
        continue
    for a in connection.account.get_assignments(course_id):
        if a.due_date is None or a.submissions_status == "Submitted":
            continue
        time_left = a.due_date - now
        if time_left.total_seconds() < 0:
            continue
        upcoming.append((time_left.days, a.name, course.full_name))

upcoming.sort()  # soonest first

if MODE == "summary":
    if upcoming:
        lines = [f"- {name} ({course}): {days} days left" for days, name, course in upcoming]
        notify("\n".join(lines), title="Good morning! Here's what's due")
    else:
        notify("Nothing due. Enjoy your day!", title="Good morning!")
else:
    for days, name, course in upcoming:
        if days <= 2:
            notify(f"{name} ({course}) is due in {days} days!")
            