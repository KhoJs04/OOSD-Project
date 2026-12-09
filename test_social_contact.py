from datetime import date
from social.Social_Contact import Social_Contact


contact = Social_Contact(
    "C001",
    "Alex",
    7,
    date(2026, 12, 1)
)

print(
    "Reminder before contact:",
    contact.needsReminder(date(2026, 12, 9))
)

contact.markContacted(date(2026, 12, 9))

print(
    "Reminder after contact:",
    contact.needsReminder(date(2026, 12, 9))
)

print("Next contact:", contact.getNextContactDate())

print(
    "Details updated:",
    contact.updateDetails({
        "name": "Alex Tan",
        "intervalDays": 14
    })
)

print("Name:", contact.getDetails()["name"])
print("New next contact:", contact.getNextContactDate())

print(
    "Invalid interval rejected:",
    contact.updateDetails({"intervalDays": 0}) is False
)