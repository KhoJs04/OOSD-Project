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
            print("1. Add daily movement")
            print("2. View a saved movement record")
            print("3. Edit a saved movement record")
            print("4. Delete a saved movement record")
            print("5. Show break schedule starting now")
            print("6. Suggest a workout")
            print("7. Select a record to view points and score")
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
                            "A record already exists for this date. "
                            "Use the edit option."
                        )
                        continue

                    saved = self._module.addRecord(record)
                    self.displayResult(
                        "Record saved." if saved else "Could not save the record."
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
                        self.displayResult("Breaks completed: Yes")
                    else:
                        self.displayResult("Breaks completed: No")

                elif choice == "3":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    self.displayResult(f"Editing the record for {record['date']}.")
                    day = date.fromisoformat(record["date"])
                    updatedRecord = self._readMovementValues(day, record["id"])
                    updatedRecord.pop("id")

                    saved = self._module.updateRecord(
                        record["id"], updatedRecord
                    )
                    self.displayResult(
                        "Record updated." if saved else "Could not update the record."
                    )

                elif choice == "4":
                    record = self._selectRecord()

                    if record is None:
                        continue

                    answer = input(
                        f"Delete the record for {record['date']}? (y/n): "
                    ).strip().lower()

                    if answer == "y":
                        saved = self._module.deleteRecord(record["id"])
                        self.displayResult(
                            "Record deleted." if saved else "Could not delete the record."
                        )
                    else:
                        self.displayResult("Deletion cancelled.")

                elif choice == "5":
                    self.showBreak()

                elif choice == "6":
                    self.showPoints()

                elif choice == "7":
                    self.showPoints()

                else:
                    self.displayResult("Choose a valid menu option.")
            except ValueError as error:
                self.displayResult(str(error))

    def readInput(self):
        enteredDate = input(
            "Date (YYYY-MM-DD, or Enter for today): "
        ).strip()

        try:
            if enteredDate:
                day = date.fromisoformat(enteredDate)
            else:
                day = date.today()
        except ValueError:
            raise ValueError("Enter a valid date using YYYY-MM-DD.")

        recordId = "M" + day.strftime("%Y%m%d")
        return self._readMovementValues(day, recordId)

    def _readMovementValues(self, day, recordId):
        try:
            self.__stepInput = int(input("Steps completed: "))
            self.__minutesInput = int(input("Active minutes completed: "))
        except ValueError:
            raise ValueError("Enter whole numbers for steps and minutes.")

        answer = input(
            "Completed your planned movement breaks? (y/n): "
        ).strip().lower()

        if answer not in ["y", "n"]:
            raise ValueError("Enter y or n for break completion.")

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
                "Steps must be zero or above. "
                "Active minutes must be between 0 and 1440."
            )

        return self._inputData.copy()

    def _selectRecord(self):
        records = self._module.getAllRecords()

        if not records:
            self.displayResult("No saved movement records. Add a record first.")
            return None

        print("\n--- Saved Movement Records ---")

        for number, record in enumerate(records, start=1):
            print(
                f"{number}. {record['date']} | "
                f"{record['steps']} steps | "
                f"{record['activeMinutes']} active minutes"
            )

        print("0. Cancel")

        while True:
            try:
                selected = int(input("Choose a record number: "))
            except ValueError:
                self.displayResult("Enter a whole-number choice.")
                continue

            if selected == 0:
                return None

            if 1 <= selected <= len(records):
                return records[selected - 1]

            self.displayResult("Choose one of the listed record numbers.")

    def showBreak(self):
        current = datetime.now()
        schedule = self._module.generateScheduleBreak(current.time())

        self.displayResult(
            f"Break schedule starting from now ({current.strftime('%H:%M')}):"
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
        self.displayResult(f"Vitality points: {self.__vitalityPoints}")
        self.displayResult(f"Movement score: {score:.2f}/100")
        return records[selected - 1]

    def _selectRecord(self):
        records = self._module.getAllRecords()

        if not records:
            self.displayResult("No saved movement records. Add a record first.")
            return None

        print("\n--- Saved Movement Records ---")

        for number, record in enumerate(records, start=1):
            print(
                f"{number}. {record['date']} | "
                f"{record['steps']} steps | "
                f"{record['activeMinutes']} active minutes"
            )

        print("0. Cancel")

        while True:
            try:
                selected = int(input("Choose a record number: "))
            except ValueError:
                self.displayResult("Enter a whole-number choice.")
                continue

            if selected == 0:
                return None

            if 1 <= selected <= len(records):
                return records[selected - 1]

            self.displayResult("Choose one of the listed record numbers.")

    def showBreak(self):
        current = datetime.now()
        schedule = self._module.generateScheduleBreak(current.time())

        self.displayResult(
            f"Break schedule starting from now ({current.strftime('%H:%M')}):"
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
        self.displayResult(f"Vitality points: {self.__vitalityPoints}")
        self.displayResult(f"Movement score: {score:.2f}/100")

