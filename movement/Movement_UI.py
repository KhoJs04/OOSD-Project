# Class: Movement_UI
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from datetime import date, datetime
from core.Module_UI import Module_UI


class Movement_UI(Module_UI):
    def __init__(self, module):
        super().__init__("Movement", module)

        self.__timerBreak = ""
        self.__stepInput = 0
        self.__minutesInput = 0
        self.__vitalityPoints = 0
        self.__breakCompleted = False

    def show(self):
        while True:
            print("**************************************")
            print("--- Movement Menu ---")
            print("1. Add movement")
            print("2. View movement")
            print("3. Edit movement")
            print("4. Delete movement")
            print("5. Break times")
            print("6. Workout ideas")
            print("7. Points and score")
            print("0. Back")
            print("**************************************")

            choice = input("Pick an option: ").strip()

            try:
                if choice == "0":
                    return

                elif choice == "1":
                    record = self.readInput()
                    day = date.fromisoformat(record["date"])

                    if self._module.getRecords(day):
                        self.displayResult(
                            "You already added movement for this date. "
                            "Choose 3 to edit it."
                        )
                        continue

                    saved = self._module.addRecord(record)
                    self.displayResult(
                        "Saved." if saved else "Could not save. Please try again."
                    )

                elif choice == "2":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    self.displayResult(f"Date: {record['date']}")
                    self.displayResult(f"Steps: {record['steps']}")
                    self.displayResult(
                        f"Active minutes: {record['activeMinutes']}"
                    )

                    if record["breakCompleted"]:
                        self.displayResult("Finished planned breaks: Yes")
                    else:
                        self.displayResult("Finished planned breaks: No")

                elif choice == "3":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    self.displayResult(f"Enter the new values for {record['date']}.")
                    day = date.fromisoformat(record["date"])
                    updatedRecord = self._readMovementValues(day, record["id"])
                    updatedRecord.pop("id")

                    saved = self._module.updateRecord(
                        record["id"], updatedRecord
                    )
                    self.displayResult(
                        "Changes saved." if saved else "Could not save your changes. Please try again."
                    )

                elif choice == "4":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    answer = input(
                        f"Delete this record ({record['date']})? (y/n): "
                    ).strip().lower()

                    if answer == "y":
                        deleted = self._module.deleteRecord(record["id"])
                        self.displayResult(
                            "Record deleted." if deleted
                            else "Could not delete. Please try again."
                        )
                    else:
                        self.displayResult("Cancelled. Your record is still there.")

                elif choice == "5":
                    self.showBreak()

                elif choice == "6":
                    enteredDate = input(
                        "Date (YYYY-MM-DD, Enter = today): "
                    ).strip()

                    try:
                        day = date.fromisoformat(enteredDate) if enteredDate else date.today()
                    except ValueError:
                        raise ValueError("Enter a valid date, like 2026-12-06.")

                    for suggestion in self._module.getRecommendations({"date": day}):
                        self.displayResult(suggestion)

                elif choice == "7":
                    self.showPoints()

                else:
                    self.displayResult("Pick a menu number from 0 to 7.")

            except ValueError as error:
                self.displayResult(str(error))

    def readInput(self):
        enteredDate = input(
            "Date (YYYY-MM-DD, Enter = today): "
        ).strip()

        try:
            if enteredDate:
                day = date.fromisoformat(enteredDate)
            else:
                day = date.today()
        except ValueError:
            raise ValueError("Enter a valid date, like 2026-12-01.")

        recordId = "M" + day.strftime("%Y%m%d")
        return self._readMovementValues(day, recordId)

    def _readMovementValues(self, day, recordId):
        try:
            self.__stepInput = int(input("Steps: "))
            self.__minutesInput = int(input("Active minutes: "))
        except ValueError:
            raise ValueError("Use whole numbers for steps and minutes.")

        answer = input(
            "Did you finish your planned breaks? (y/n): "
        ).strip().lower()

        if answer not in ["y", "n"]:
            raise ValueError("Please type y or n.")

        self.__breakCompleted = answer == "y"

        self._inputData = {
            "id": recordId,
            "date": day.isoformat(),
            "steps": self.__stepInput,
            "activeMinutes": self.__minutesInput,
            "breakCompleted": self.__breakCompleted
        }

        if not self._module.validateRecord(self._inputData):
            raise ValueError(
                "Steps must be 0 or more. "
                "Active minutes must be from 0 to 1440."
            )

        return self._inputData.copy()

    def _selectRecord(self):
        records = self._module.getAllRecords()

        if not records:
            self.displayResult("No records yet. Choose 1 to add one.")
            return None

        print("\n--- Your Movement Records ---")

        for number, record in enumerate(records, start=1):
            print(
                f"{number}. {record['date']} | "
                f"{record['steps']} steps | "
                f"{record['activeMinutes']} active minutes"
            )

        print("0. Back")

        while True:
            try:
                selected = int(input("Pick a record number: "))
            except ValueError:
                self.displayResult("Type a whole number from the list.")
                continue

            if selected == 0:
                return None

            if 1 <= selected <= len(records):
                return records[selected - 1]

            self.displayResult("That number is not in the list. Try again.")

    def showBreak(self):
        current = datetime.now()
        schedule = self._module.generateScheduleBreak(current.time())

        self.displayResult(
            f"Your next breaks (starting now, {current.strftime('%H:%M')}):"
        )

        for item in schedule:
            self.__timerBreak = item["time"]
            self.displayResult(
                f"{item['date']} {self.__timerBreak} - "
                f"{item['activity']} - {item['durationMinutes']} minutes"
            )

    def showPoints(self):
        record = self._selectRecord()

        if record is None:
            return

        day = date.fromisoformat(record["date"])
        self.__vitalityPoints = self._module.calculatePoints(record)
        score = self.getModuleScore(day)

        self.displayResult(f"Date: {record['date']}")
        self.displayResult(f"Points earned: {self.__vitalityPoints}")
        self.displayResult(f"Movement score: {score:.2f}/100")

        print("\n--- How You Get Points ---")
        print("Hit your step goal: +10 points")
        print("Hit your active-minute goal: +10 points")
        print("Finish your planned breaks: +5 points")
        print("Full points: 25 for one daily record")

        print("\n--- How Your Score Works ---")
        print("Steps towards your goal: up to 40/100")
        print("Active minutes towards your goal: up to 40/100")
        print("Finish your planned breaks: 20/100")
        print("Full score: 100/100")
