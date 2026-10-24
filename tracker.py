import os
import requests
from datetime import datetime
from dotenv import load_dotenv
from gradescopeapi.classes.connection import GSConnection

load_dotenv()
TOPIC = os.getenv("NTFY_TOPIC")
CURRENT_SEMESTER = ("Fall", "2026")

connection = GSConnection()
connection.login(os.getenv("GS_EMAIL"), os.getenv("GS_PASSWORD"))
courses = connection.account.get_courses()

now = datetime.now().astimezone()

for course_id, course in courses["student"].items():
    if (course.semester, course.year) != CURRENT_SEMESTER:
        continue

    for a in connection.account.get_assignments(course_id):
        # skip things with no deadline, and things you already turned in
        if a.due_date is None or a.submissions_status == "Submitted":
            continue

        time_left = a.due_date - now
        if time_left.total_seconds() < 0:
            continue  # already past due

        days_left = time_left.days
        print(f"{a.name} ({course.full_name}) - {days_left} days left")

        if days_left <= 2:
            requests.post(
                f"https://ntfy.sh/{TOPIC}",
                data=f"{a.name} ({course.full_name}) is due in {days_left} days!".encode("utf-8"),
            )