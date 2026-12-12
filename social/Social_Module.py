# Class: Social_Module
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from copy import deepcopy
from datetime import date
from core.Health_Module import Health_Module
from social.Social_Contact import Social_Contact

class Social_Module(Health_Module):
    def __init__(self, storage):
        super().__init__("social", "Bond & Connect", storage)

        self.__contacts = []

        self.__moodOptions = [
            "Lonely",
            "Exhausted",
            "Normal",
            "Full of energy"
        ]

        self.__outingIdeas = [
            "Study together at the library",
            "Take a short walk",
            "Have a simple meal together",
            "Join a campus activity"
        ]

        self.__icebreakers = [
            "How has your week been?",
            "Want to study together?",
            "Have you watched anything good lately?",
            "Want to go for a short walk?"
        ]

        savedContacts = storage.getSection("social").get("contacts", [])

        for details in savedContacts:
            contact = Social_Contact(
                details["contactId"],
                details["name"],
                details["intervalDays"],
                date.fromisoformat(details["lastContactDate"])
            )

            self.__contacts.append(contact)

        if not isinstance(self._records, list):
            raise ValueError("Saved Social records must be a list.")

        for record in self._records:
            if not self.validateRecord(record):
                raise ValueError("Check the saved Social records in the JSON file.")

        section = storage.getSection("social")

        if section and section.get("dailyResults") != self._buildDailyResults():
            if not self._saveRecords():
                raise ValueError("Could not update the saved Social scores.")

    def validateRecord(self, record):
        if not isinstance(record, dict):
            return False

        recordId = record.get("id")
        mood = record.get("mood")
        activityDone = record.get("socialActivityDone")

        if not isinstance(recordId, str) or not recordId.strip():
            return False

        try:
            recordDate = date.fromisoformat(record.get("date"))
        except (TypeError, ValueError):
            return False

        if recordDate.isoformat() != record.get("date"):
            return False

        if mood not in self.__moodOptions:
            return False

        if type(activityDone) is not bool:
            return False

        return True

    def checkMood(self, mood):
        if mood not in self.__moodOptions:
            raise ValueError("Pick one of the mood options.")

        if mood == "Lonely":
            return "Try to find someone you trust to chat with."

        if mood == "Exhausted":
            return (
                "Keep it short today. Try a quick call "
                "with a friend or family member."
            )

        if mood == "Normal":
            return (
                "Try studying together or taking "
                "a short walk with a friend."
            )

        return "Try a group activity or plan a meal with friends."

    def calculateScore(self, day):
        result = self.getDailyResult(day)

        if result is None:
            self._score = 0.0
        else:
            self._score = result["socialScore"]

        return self._score

    def getDailyResult(self, day):
        records = self.getRecords(day)

        if not records:
            return None

        record = records[-1]
        moodPoints = {
            "Lonely": 25,
            "Exhausted": 25,
            "Normal": 75,
            "Full of energy": 100
        }
        activityPoints = 100 if record["socialActivityDone"] else 0

        return {
            "date": day.isoformat(),
            "mood": record["mood"],
            "socialEngagementScore": activityPoints,
            "mentalWellbeingScore": moodPoints[record["mood"]],
            "socialScore": 50.0 + activityPoints * 0.5
        }

    def _buildDailyResults(self):
        results = {}

        for record in self._records:
            day = date.fromisoformat(record["date"])
            results[record["date"]] = self.getDailyResult(day)

        return results

    def _saveRecords(self):
        oldSection = self._storage.getSection("social")
        newSection = deepcopy(oldSection)
        newSection["records"] = deepcopy(self._records)
        newSection["dailyResults"] = self._buildDailyResults()
        self._storage.setSection("social", newSection)

        if self._storage.saveData():
            return True

        self._records = deepcopy(oldSection.get("records", []))
        self._storage.setSection("social", oldSection)
        return False

    def getRecommendations(self, context):
        day = context.get("date", date.today())
        records = self.getRecords(day)

        if not records:
            return ["Record your mood for this day first."]

        record = records[-1]
        mood = record["mood"]

        sleepRecords = self._storage.getSection("sleep").get("records", [])
        sleepResult = None

        for sleepRecord in sleepRecords:
            if sleepRecord.get("date") == day.isoformat():
                sleepResult = sleepRecord

        if sleepResult is not None:
            quality = sleepResult.get("sleepQuality")
            hours = sleepResult.get("hoursSlept")
            lowQuality = type(quality) in (int, float) and 1 <= quality <= 2
            shortSleep = type(hours) in (int, float) and 0 < hours < 6

            if lowQuality or shortSleep:
                return [
                    "Your sleep was short or rated low. Keep plans simple today.",
                    "Try a short call or sit with a friend for a while.",
                    "Not sure what to say? Try: " + self.__icebreakers[0]
                ]

        suggestions = [self.checkMood(mood)]

        if mood == "Lonely":
            suggestions.append(self.__outingIdeas[1])

        elif mood == "Normal":
            suggestions.append(self.__outingIdeas[0])

        elif mood == "Full of energy":
            suggestions.append(self.__outingIdeas[3])

        suggestions.append(
            "Not sure what to say? Try: " + self.__icebreakers[0]
        )

        return suggestions
    def addContact(self, contact):
        if not isinstance(contact, Social_Contact):
            return False

        newId = contact.getDetails()["contactId"]

        for existingContact in self.__contacts:
            if existingContact.getDetails()["contactId"] == newId:
                return False

        self.__contacts.append(contact)

        if self._saveContacts():
            return True

        self.__contacts.pop()
        return False

    def _saveContacts(self):
        oldSection = self._storage.getSection("social")
        newSection = self._storage.getSection("social")

        contactDetails = []

        for contact in self.__contacts:
            contactDetails.append(contact.getDetails())

        newSection["contacts"] = contactDetails
        self._storage.setSection("social", newSection)

        if self._storage.saveData():
            return True

        self._storage.setSection("social", oldSection)
        return False
    
    def removeContact(self, id):
        for index, contact in enumerate(self.__contacts):
            if contact.getDetails()["contactId"] == id:
                removedContact = self.__contacts.pop(index)

                if self._saveContacts():
                    return True

                self.__contacts.insert(index, removedContact)
                return False

        return False

    def markContacted(self, id, day):
        for contact in self.__contacts:
            if contact.getDetails()["contactId"] == id:
                oldDate = contact.getDetails()["lastContactDate"]

                contact.markContacted(day)

                if self._saveContacts():
                    return True

                contact.updateDetails({
                    "lastContactDate": oldDate
                })
                return False

        return False

    def getContactReminders(self, day):
        if type(day) is not date:
            raise ValueError("Enter a valid date.")

        reminders = []

        for contact in self.__contacts:
            if contact.needsReminder(day):
                details = contact.getDetails()

                details["nextContactDate"] = (
                    contact.getNextContactDate().isoformat()
                )

                reminders.append(details)

        return reminders

    def getContacts(self):
        contacts = []

        for contact in self.__contacts:
            contacts.append(contact.getDetails())

        return contacts

    def getMoodOptions(self):
        return self.__moodOptions.copy()
