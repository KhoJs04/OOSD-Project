# Class: Food_UI
#Done by: Mohammad Haziq Hawwas bin Saharuddin (111106)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from datetime import date, datetime
from core.Module_UI import Module_UI


class Food_UI(Module_UI):
    def __init__(self, module):
        super().__init__("Food", module)
        self.__mealTagInput = ""
        self.__waterInput = None
        self.__mealTips = []
        self.__alertMessage = ""

    def show(self):
        while True:
            print("\n**************************************")
            print("--- Food Menu ---")
            print("1. Add meal / water")
            print("2. Meal ideas")
            print("3. Today's food score and sugar warning")
            print("4. View entries")
            print("5. Edit an entry")
            print("6. Delete an entry")
            print("0. Back")
            print("**************************************")
            choice = input("Choose an option: ").strip()
            try:
                if choice == "0":
                    return
                elif choice == "1":
                    self._logEntries()
                elif choice == "2":
                    self.showMealTips()
                elif choice == "3":
                    self._showScoreAndAlert()
                elif choice == "4":
                    self._showRecords()
                elif choice == "5":
                    self._editEntry()
                elif choice == "6":
                    self._deleteEntry()
                else:
                    self.displayResult("Choose a menu number from 0 to 6.")
            except ValueError as error:
                self.displayResult(str(error))

    def readInput(self):
        today = date.today()
        print(f"\nDate: {today.isoformat()}")
        self.__mealTagInput = self._readMealTag()
        mealTime = None
        if self.__mealTagInput:
            mealTime = self._readMealTime(useNow=True)
        self.__waterInput = self._readWaterAmount()
        self._inputData = {
            "date": today.isoformat(), "tag": self.__mealTagInput,
            "mealTime": mealTime, "ml": self.__waterInput
        }
        return self._inputData.copy()

    def _readMealTag(self, currentTag=None):
        tags = self._module.getMealTags()
        print("\nMeal types:")
        for number, tag in enumerate(tags, start=1):
            print(f"{number}. {tag}")
        print("Healthy and balanced meals add to your food score.")
        if currentTag is None:
            prompt = "Meal type (number or word, Enter to skip): "
        else:
            prompt = f"Meal type (Enter to keep {currentTag}): "
        answer = input(prompt).strip().lower()
        if not answer:
            return currentTag or ""
        if answer.isdigit():
            number = int(answer)
            if 1 <= number <= len(tags):
                return tags[number - 1]
        if answer in tags:
            return answer
        raise ValueError("Pick healthy, balanced, oily or sugary.")

    def _readMealTime(self, currentTime=None, useNow=False):
        if currentTime is not None:
            prompt = f"Meal time (HH:MM, Enter to keep {currentTime}): "
        elif useNow:
            prompt = "Meal time (HH:MM, Enter for now): "
        else:
            prompt = "Meal time (HH:MM, Enter to skip): "
        answer = input(prompt).strip()
        if not answer:
            if currentTime is not None:
                return currentTime
            if useNow:
                return datetime.now().strftime("%H:%M")
            return None
        try:
            return datetime.strptime(answer, "%H:%M").strftime("%H:%M")
        except ValueError:
            raise ValueError("Enter a time like 13:30.")

    def _readWaterAmount(self, currentAmount=None):
        if currentAmount is None:
            prompt = "Total water today in ml (Enter to skip): "
        else:
            prompt = f"New total water in ml (Enter to keep {currentAmount:g}): "
        answer = input(prompt).strip()
        if not answer:
            return currentAmount
        try:
            amount = float(answer)
        except ValueError:
            raise ValueError("Enter a number for water, like 1000.")
        if not 0 <= amount <= 10000:
            raise ValueError("Water must be from 0 to 10000 ml.")
        return amount

    def _logEntries(self):
        data = self.readInput()
        day = date.fromisoformat(data["date"])
        if not data["tag"] and data["ml"] is None:
            self.displayResult("Nothing entered.")
            return
        if data["tag"]:
            saved = self._module.logMeal(data["tag"], day, data["mealTime"])
            self.displayResult("Meal saved." if saved else "Could not save the meal.")
        if data["ml"] is not None:
            saved = self._module.setWaterIntake(day, data["ml"])
            if saved:
                self.displayResult(f"Today's water total is now {data['ml']:g} ml.")
            else:
                self.displayResult("Could not save the water total.")

    def showMealTips(self):
        default = self._module.getPrepTimeMinutes()
        answer = input(
            f"How many minutes do you have to prepare a meal? (Enter for {default}): "
        ).strip()
        try:
            minutes = int(answer) if answer else default
        except ValueError:
            raise ValueError("Enter a whole number of minutes.")
        self.__mealTips = self._module.getRecommendations({
            "date": date.today(), "prepTimeMinutes": minutes
        })
        print(f"\n--- Meal ideas for {minutes} minutes ---")
        for tip in self.__mealTips:
            self.displayResult(tip)

    def showAlert(self):
        self.__alertMessage = self._module.predictEnergyCrash(date.today())
        self.displayResult(self.__alertMessage)

    def _showScoreAndAlert(self):
        today = date.today()
        result = self._module.getDailyResult(today)
        score = self.getModuleScore(today)
        self.displayResult(f"Date: {today.isoformat()}")
        if result["mealCount"]:
            self.displayResult(f"Food score: {score:.2f}/100")
            self.displayResult(
                f"Healthy/balanced meals: {result['wholesomeMeals']} | "
                f"Oily/sugary meals: {result['processedMeals']}"
            )
        else:
            self.displayResult("Add a meal to see your food score.")
        self.displayResult(
            f"Water: {result['waterIntakeMl']:g} / {result['waterTargetMl']:g} ml"
        )
        print("Food score = healthy/balanced meals / all meals x 100.")
        print("Water does not change your food score.")
        self.showAlert()

    def _printRecord(self, number, record):
        if record["type"] == "meal":
            mealTime = record.get("mealTime") or "not saved"
            print(
                f"{number}. {record['date']} - Meal: {record['tag']} - "
                f"Time: {mealTime}"
            )
        else:
            print(f"{number}. {record['date']} - Daily water total: {record['ml']:g} ml")

    def _showRecords(self):
        records = self._module.getAllRecords()
        if not records:
            self.displayResult("No food entries yet.")
            return
        records.reverse()
        print("\n--- Your food entries ---")
        for number, record in enumerate(records, start=1):
            self._printRecord(number, record)

    def _selectRecord(self):
        records = self._module.getAllRecords()
        if not records:
            self.displayResult("No food entries yet.")
            return None
        records.reverse()
        print("\n--- Pick a food entry ---")
        for number, record in enumerate(records, start=1):
            self._printRecord(number, record)
        print("0. Cancel")
        try:
            choice = int(input("Pick an entry number: "))
        except ValueError:
            raise ValueError("Enter an entry number.")
        if choice == 0:
            return None
        if not 1 <= choice <= len(records):
            raise ValueError("Pick a number from the list.")
        return records[choice - 1]

    def _editEntry(self):
        record = self._selectRecord()
        if record is None:
            return
        self.displayResult(f"Enter the new values for {record['date']}.")
        if record["type"] == "meal":
            self.__mealTagInput = self._readMealTag(record["tag"])
            mealTime = self._readMealTime(record.get("mealTime"))
            data = {"tag": self.__mealTagInput, "mealTime": mealTime}
        else:
            self.__waterInput = self._readWaterAmount(record["ml"])
            data = {"ml": self.__waterInput}
        if self._module.updateRecord(record["id"], data):
            self.displayResult("Changes saved.")
        else:
            self.displayResult("Could not save your changes.")

    def _deleteEntry(self):
        record = self._selectRecord()
        if record is None:
            return
        answer = input("Delete this entry? (y/n): ").strip().lower()
        if answer not in ["y", "n"]:
            raise ValueError("Enter y or n.")
        if answer == "n":
            self.displayResult("Cancelled. Your entry is still saved.")
            return
        if self._module.deleteRecord(record["id"]):
            self.displayResult("Entry deleted.")
        else:
            self.displayResult("Could not delete the entry.")
