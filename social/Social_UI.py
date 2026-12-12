# Class: Social_UI
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from datetime import date
from core.Module_UI import Module_UI
from social.Social_Contact import Social_Contact


class Social_UI(Module_UI):
    def __init__(self, module):
        super().__init__("Social", module)

        self.__moodInput = ""
        self.__contactList = []
        self.__contactReminders = []
        self.__outingSuggestions = []

    def show(self):
        while True:
            print("\n**************************************")
            print("--- Social Menu ---")
            print("1. Add daily mood")
            print("2. View daily mood")
            print("3. Edit daily mood")
            print("4. Delete daily mood")
            print("5. Get social activity ideas")
            print("6. Manage contacts")
            print("7. Show contact reminders")
            print("8. Show social score")
            print("0. Return")
            print("**************************************")

            choice = input("Choose an option: ").strip()

            try:
                if choice == "0":
                    return

                elif choice == "1":
                    record = self.readInput()
                    day = date.fromisoformat(record["date"])

                    if self._module.getRecords(day):
                        self.displayResult(
                            "You already have a record for this day. "
                            "Use the edit option."
                        )
                        continue

                    if self._module.addRecord(record):
                        self.displayResult("Record saved.")
                    else:
                        self.displayResult("Could not save the record.")

                elif choice == "2":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    self.displayResult(f"Date: {record['date']}")
                    self.displayResult(f"Mood: {record['mood']}")

                    if record["socialActivityDone"]:
                        self.displayResult("Social activity done: Yes")
                    else:
                        self.displayResult("Social activity done: No")

                elif choice == "3":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    day = date.fromisoformat(record["date"])

                    updatedRecord = self._readMoodRecord(
                        day, record["id"]
                    )
                    updatedRecord.pop("id")

                    if self._module.updateRecord(
                        record["id"], updatedRecord
                    ):
                        self.displayResult("Record updated.")
                    else:
                        self.displayResult("Could not update the record.")

                elif choice == "4":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    answer = input(
                        "Delete this record? (y/n): "
                    ).strip().lower()

                    if answer == "y":
                        if self._module.deleteRecord(record["id"]):
                            self.displayResult("Record deleted.")
                        else:
                            self.displayResult(
                                "Could not delete the record."
                            )
                    else:
                        self.displayResult("Deletion cancelled.")

                elif choice == "5":
                    self.showOuting()

                elif choice == "6":
                    self._manageContacts()

                elif choice == "7":
                    self.showContactReminders()

                elif choice == "8":
                    self.showScore()

                else:
                    self.displayResult(
                        "Choose one of the listed menu numbers."
                    )

            except ValueError as error:
                self.displayResult(str(error))

    def readInput(self):
        day = self._readDate(
            "Date (YYYY-MM-DD, or Enter for today): "
        )

        recordId = "S" + day.strftime("%Y%m%d")

        return self._readMoodRecord(day, recordId)

    def _readMoodRecord(self, day, recordId):
        moods = self._module.getMoodOptions()

        print(f"\nDate: {day.isoformat()}")
        print("How do you feel?")

        for number, mood in enumerate(moods, start=1):
            print(f"{number}. {mood}")

        try:
            choice = int(input("Choose your mood: "))
        except ValueError:
            raise ValueError("Enter a mood number.")

        if choice < 1 or choice > len(moods):
            raise ValueError(
                "Choose one of the listed mood numbers."
            )

        self.__moodInput = moods[choice - 1]

        answer = input(
            "Did you do a social activity, such as a call "
            "or meeting a friend? (y/n): "
        ).strip().lower()

        if answer not in ["y", "n"]:
            raise ValueError("Enter y or n.")

        self._inputData = {
            "id": recordId,
            "date": day.isoformat(),
            "mood": self.__moodInput,
            "socialActivityDone": answer == "y"
        }

        if not self._module.validateRecord(self._inputData):
            raise ValueError("Please check your social record.")

        return self._inputData.copy()

    def _readDate(self, prompt):
        enteredDate = input(prompt).strip()

        try:
            if enteredDate:
                return date.fromisoformat(enteredDate)

            return date.today()

        except ValueError:
            raise ValueError(
                "Enter a valid date using YYYY-MM-DD."
            )

    def _selectRecord(self):
        records = self._module.getAllRecords()

        if not records:
            self.displayResult("No social records yet.")
            return None

        print("\n--- Pick a Record ---")

        for number, record in enumerate(records, start=1):
            print(
                f"{number}. {record['date']} - "
                f"{record['mood']}"
            )

        print("0. Cancel")

        try:
            choice = int(input("Choose a record: "))
        except ValueError:
            raise ValueError("Enter a record number.")

        if choice == 0:
            return None

        if choice < 1 or choice > len(records):
            raise ValueError(
                "Choose one of the listed record numbers."
            )

        return records[choice - 1]

    def showOuting(self):
        record = self._selectRecord()

        if record is None:
            return

        day = date.fromisoformat(record["date"])

        self.__outingSuggestions = (
            self._module.getRecommendations({"date": day})
        )

        print("\n--- Some Ideas for You ---")

        for suggestion in self.__outingSuggestions:
            self.displayResult(suggestion)

    def _manageContacts(self):
        while True:
            print("\n--- Contact Menu ---")
            print("1. Add a contact")
            print("2. View contacts")
            print("3. Mark someone as contacted")
            print("4. Remove a contact")
            print("0. Return")

            choice = input("Choose an option: ").strip()

            try:
                if choice == "0":
                    return

                elif choice == "1":
                    self._addContact()

                elif choice == "2":
                    self._showContacts()

                elif choice == "3":
                    contact = self._selectContact()

                    if contact is None:
                        continue

                    day = self._readDate(
                        "Date you contacted them "
                        "(YYYY-MM-DD, or Enter for today): "
                    )

                    if self._module.markContacted(
                        contact["contactId"], day
                    ):
                        self.displayResult("Contact date updated.")
                    else:
                        self.displayResult(
                            "Could not update the contact date."
                        )

                elif choice == "4":
                    contact = self._selectContact()

                    if contact is None:
                        continue

                    answer = input(
                        f"Remove {contact['name']}? (y/n): "
                    ).strip().lower()

                    if answer == "y":
                        if self._module.removeContact(
                            contact["contactId"]
                        ):
                            self.displayResult("Contact removed.")
                        else:
                            self.displayResult(
                                "Could not remove the contact."
                            )
                    else:
                        self.displayResult("Removal cancelled.")

                else:
                    self.displayResult(
                        "Choose one of the listed menu numbers."
                    )

            except ValueError as error:
                self.displayResult(str(error))

    def _addContact(self):
        name = input("Contact name: ").strip()

        try:
            intervalDays = int(input(
                "How many days between keeping in touch? "
            ))
        except ValueError:
            raise ValueError("Enter a whole number of days.")

        lastContactDate = self._readDate(
            "Last contact date "
            "(YYYY-MM-DD, or Enter for today): "
        )

        self.__contactList = self._module.getContacts()

        usedIds = []

        for contact in self.__contactList:
            usedIds.append(contact["contactId"])

        number = 1
        contactId = "C" + str(number)

        while contactId in usedIds:
            number += 1
            contactId = "C" + str(number)

        contact = Social_Contact(
            contactId,
            name,
            intervalDays,
            lastContactDate
        )

        if self._module.addContact(contact):
            self.displayResult("Contact saved.")
        else:
            self.displayResult("Could not save the contact.")

    def _showContacts(self):
        self.__contactList = self._module.getContacts()

        if not self.__contactList:
            self.displayResult("No contacts saved yet.")
            return

        print("\n--- Your Contacts ---")

        for number, contact in enumerate(
            self.__contactList, start=1
        ):
            print(f"\n{number}. {contact['name']}")
            print(
                f"Keep in touch every "
                f"{contact['intervalDays']} days"
            )
            print(
                f"Last contacted: {contact['lastContactDate']}"
            )

    def _selectContact(self):
        self.__contactList = self._module.getContacts()

        if not self.__contactList:
            self.displayResult("No contacts saved yet.")
            return None

        print("\n--- Pick a Contact ---")

        for number, contact in enumerate(
            self.__contactList, start=1
        ):
            print(f"{number}. {contact['name']}")

        print("0. Cancel")

        try:
            choice = int(input("Choose a contact: "))
        except ValueError:
            raise ValueError("Enter a contact number.")

        if choice == 0:
            return None

        if choice < 1 or choice > len(self.__contactList):
            raise ValueError(
                "Choose one of the listed contact numbers."
            )

        return self.__contactList[choice - 1]

    def showContactReminders(self):
        self.__contactReminders = (
            self._module.getContactReminders(date.today())
        )

        if not self.__contactReminders:
            self.displayResult("No contact reminders for today.")
            return

        print("\n--- Time to Keep in Touch ---")

        for contact in self.__contactReminders:
            print(f"\nName: {contact['name']}")
            print(
                f"Last contacted: {contact['lastContactDate']}"
            )
            print(
                f"Reminder date: {contact['nextContactDate']}"
            )

    def showScore(self):
        record = self._selectRecord()

        if record is None:
            return

        day = date.fromisoformat(record["date"])
        score = self.getModuleScore(day)
        result = self._module.getDailyResult(day)

        self.displayResult(f"Date: {record['date']}")
        self.displayResult(f"Social score: {score:.2f}/100")
        self.displayResult(f"Social activity points: {result['socialEngagementScore']}/100")
        self.displayResult(f"Mood points: {result['mentalWellbeingScore']}/100")

        print("\n--- How Your Score Works ---")
        print("Record your mood: 50 points")
        print("Do a social activity: another 50 points")
        print("Full score: 100/100")
        print("Your mood choice does not reduce your score.")
        print("Mood points are separate from your Social and Vitality scores.")
        print("Mood points: Lonely/Exhausted = 25, Normal = 75, Full of energy = 100.")
