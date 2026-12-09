from datetime import date, timedelta
from data.Json_Storage import Json_Storage
from social.Social_Module import Social_Module
from social.Social_Contact import Social_Contact


def main():
    storage = Json_Storage("data/social_test.json")

    if not storage.loadData():
        print("Could not load the test file.")
        return

    social = Social_Module(storage)
    today = date.today()

    # Remove our old samples before repeating the test.
    social.deleteRecord("STEST001")
    social.removeContact("CTEST001")

    record = {
        "id": "STEST001",
        "date": today.isoformat(),
        "mood": "Normal",
        "socialActivityDone": True
    }

    print("--- Mood Test ---")
    print("Record added:", social.addRecord(record))
    print("Score:", social.calculateScore(today))

    print(
        "Record edited:",
        social.updateRecord(
            "STEST001",
            {"socialActivityDone": False}
        )
    )
    print("Score after edit:", social.calculateScore(today))

    print("\nSuggestions:")

    for suggestion in social.getRecommendations({"date": today}):
        print("-", suggestion)

    contact = Social_Contact(
        "CTEST001",
        "Alex",
        7,
        today - timedelta(days=8)
    )

    print("\n--- Contact Test ---")
    print("Contact added:", social.addContact(contact))
    print("Duplicate rejected:", not social.addContact(contact))

    reminders = social.getContactReminders(today)

    print(
        "Reminder found:",
        any(
            item["contactId"] == "CTEST001"
            for item in reminders
        )
    )

    print(
        "Contact date updated:",
        social.markContacted("CTEST001", today)
    )

    reminders = social.getContactReminders(today)

    print(
        "Reminder cleared:",
        not any(
            item["contactId"] == "CTEST001"
            for item in reminders
        )
    )

    print("\n--- Reload Test ---")
    reopenedStorage = Json_Storage("data/social_test.json")

    if not reopenedStorage.loadData():
        print("Could not reopen the test file.")
        return

    reopenedSocial = Social_Module(reopenedStorage)

    expectedRecord = record.copy()
    expectedRecord["socialActivityDone"] = False

    print(
        "Record restored:",
        expectedRecord in reopenedSocial.getRecords(today)
    )

    print(
        "Contact restored:",
        contact.getDetails() in reopenedSocial.getContacts()
    )

    print("\n--- Delete Test ---")
    print("Record deleted:", reopenedSocial.deleteRecord("STEST001"))
    print("Contact deleted:", reopenedSocial.removeContact("CTEST001"))


if __name__ == "__main__":
    main()