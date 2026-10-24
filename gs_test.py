import os
from dotenv import load_dotenv
from gradescopeapi.classes.connection import GSConnection

load_dotenv()

connection = GSConnection()
connection.login(os.getenv("GS_EMAIL"), os.getenv("GS_PASSWORD"))

courses = connection.account.get_courses()
for course_id, course in courses["student"].items():
    if course.semester == "Fall" and course.year == "2026":
        print("=====", course.full_name, "=====")
        assignments = connection.account.get_assignments(course_id)
        for a in assignments:
            print(a)