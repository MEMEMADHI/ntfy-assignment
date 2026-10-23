import json
import requests
from datetime import date

with open("assignments.json") as f:
    assignments = json.load(f)

today = date.today()

for a in sorted(assignments, key=lambda a: a["due"]):
    if a["done"]:
        continue
    days_left = (date.fromisoformat(a["due"]) - today).days
    if days_left <= 2:
        requests.post(
            "https://ntfy.sh/maha-hw-x7k29q",
            data=f"{a['name']} is due in {days_left} days!".encode("utf-8"),
        )