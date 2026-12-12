# Class: Social_Contact
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from datetime import date, timedelta

class Social_Contact:
    def __init__(self, contactId, name, intervalDays, lastContactDate):
        if not isinstance(contactId, str) or not contactId.strip():
            raise ValueError("Contact ID cannot be empty.")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Enter a contact name.")

        if type(intervalDays) is not int or intervalDays < 1:
            raise ValueError(
                "Days between contacts must be a whole number above 0."
            )

        if type(lastContactDate) is not date:
            raise ValueError("Enter a valid last contact date.")

        if lastContactDate > date.today():
            raise ValueError("Last contact date cannot be in the future.")

        self.__contactId = contactId.strip()
        self.__name = name.strip()
        self.__intervalDays = intervalDays
        self.__lastContactDate = lastContactDate

    def getDetails(self):
        return {
            "contactId": self.__contactId,
            "name": self.__name,
            "intervalDays": self.__intervalDays,
            "lastContactDate": self.__lastContactDate.isoformat()
        }

    def getNextContactDate(self):
        return self.__lastContactDate + timedelta(
            days=self.__intervalDays
        )

    def needsReminder(self, day):
        if type(day) is not date:
            raise ValueError("Enter a valid date.")

        return day >= self.getNextContactDate()

    def markContacted(self, day):
        if type(day) is not date:
            raise ValueError("Enter a valid contact date.")

        if day > date.today():
            raise ValueError("Contact date cannot be in the future.")

        self.__lastContactDate = day

    def updateDetails(self, data):
        if not isinstance(data, dict) or not data:
            return False

        allowedFields = ["name", "intervalDays", "lastContactDate"]

        for field in data:
            if field not in allowedFields:
                return False

        newName = data.get("name", self.__name)
        newInterval = data.get("intervalDays", self.__intervalDays)
        newDate = data.get("lastContactDate", self.__lastContactDate)

        if not isinstance(newName, str) or not newName.strip():
            return False

        if type(newInterval) is not int or newInterval < 1:
            return False

        if isinstance(newDate, str):
            try:
                newDate = date.fromisoformat(newDate)
            except ValueError:
                return False

        if type(newDate) is not date:
            return False

        if newDate > date.today():
            return False

        self.__name = newName.strip()
        self.__intervalDays = newInterval
        self.__lastContactDate = newDate
        return True