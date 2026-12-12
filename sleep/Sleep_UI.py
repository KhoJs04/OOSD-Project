# Class: Sleep_UI
# Original author: [Teammate to fill in name]
# Matric number: [Teammate to fill in matric number]
# Integration and fixes: Kho Jia Sen (110498).
# AI assistance: ChatGPT helped review, combine and test this version.

from datetime import date, timedelta
from core.Module_UI import Module_UI


class Sleep_UI(Module_UI):
    def __init__(self, module):
        super().__init__("Sleep", module)
        self.__bedtimeInput = ""
        self.__wakeTimeInput = ""
        self.__qualityInput = 0
        self.__screenFreeInput = False
        self.__preferenceInput = ""

    def readDay(self):
        value = input("Wake date (YYYY-MM-DD, Enter = today): ").strip()
        try:
            day = date.fromisoformat(value) if value else date.today()
            if value and value != day.isoformat():
                raise ValueError
            return day
        except ValueError:
            raise ValueError("Enter a date like 2026-12-12.") from None

    def readInput(self, buffer=None):
        if buffer is None:
            buffer = self._module.getGoals()["bufferMinutes"]
        self.__bedtimeInput = input("Bedtime (HH:MM): ").strip()
        self.__wakeTimeInput = input("Wake time (HH:MM): ").strip()
        try:
            self.__qualityInput = int(input("Sleep quality (1–5): "))
        except ValueError:
            raise ValueError("Enter a whole number from 1 to 5.") from None
        answer = input(f"Screen-free for {buffer} minutes before sleep? (y/n): ").strip().lower()
        if answer not in ("y", "n"):
            raise ValueError("Please enter y or n.")
        self.__screenFreeInput = answer == "y"
        self._inputData = dict(
            bedtime=self.__bedtimeInput,
            wakeTime=self.__wakeTimeInput,
            quality=self.__qualityInput,
            screenFree=self.__screenFreeInput
        )
        return self._inputData.copy()

    def saveNight(self, edit=False):
        day = self.readDay()
        nights = self._module.getRecords(day)
        if edit and not nights:
            raise ValueError("No sleep log to edit for this date.")
        if not edit and nights:
            raise ValueError("This night already exists. Choose Edit.")
        data = self.readInput(nights[0]["bufferMinutes"] if edit else None)
        if edit:
            if not self._module.editNight(day, **data):
                raise ValueError("Could not save. Check the sleep quality and times.")
        else:
            self._module.logSleep(data["bedtime"], data["wakeTime"], data["quality"], data["screenFree"], day=day)
        self.displayResult("Changes saved." if edit else "Sleep record saved.")

    def showSleepSummary(self):
        day = self.readDay()
        nights = self._module.getRecords(day)
        if nights:
            night = nights[0]
            status = {True: "Yes", False: "No", None: "Unknown"}[night["screenFree"]]
            self.displayResult(f"Hours slept: {night['hoursSlept']:.2f} | Quality: {night['sleepQuality']}/5")
            self.displayResult(f"Screen-free: {status} | Score: {self.getModuleScore(day):g}/100")
        else:
            self.displayResult("No record for this wake date.")
        debt = self._module.calculateSleepDebt(end=day)
        days = sum(bool(self._module.getRecords(day - timedelta(days=i))) for i in range(7))
        self.displayResult(f"7-day sleep debt: {debt:g} hours across {days}/7 logged nights.")

    def showWindDown(self):
        self.__preferenceInput = input("Choose journal, stretch or quiet: ").strip().lower()
        for tip in self._module.getRecommendations({"preference": self.__preferenceInput}):
            self.displayResult(tip)

    def show(self):
        while True:
            goals = self._module.getGoals()
            print(f"\nSleep | Bedtime {goals['targetBedtime']} | Stop using screens at {self._module.curfew()}")
            print("1. Add sleep   2. View summary   3. Edit sleep   4. Delete sleep")
            print("5. Set goals   6. Wind-down routine   0. Back")
            choice = input("Choose: ").strip()
            try:
                if choice == "0":
                    return
                elif choice in ("1", "3"):
                    self.saveNight(edit=choice == "3")
                elif choice == "2":
                    self.showSleepSummary()
                elif choice == "4":
                    day = self.readDay()
                    if input("Delete this night? (y/n): ").strip().lower() == "y":
                        saved = self._module.deleteSleepLog("sleep-" + str(day))
                        self.displayResult("Record deleted." if saved else "No record deleted.")
                elif choice == "5":
                    bedtime = input("Target bedtime (HH:MM): ").strip()
                    hours = float(input("Target sleep hours: "))
                    buffer = int(input("Screen-free minutes: "))
                    self._module.setGoals(bedtime, hours, buffer)
                    self.displayResult("Sleep goals saved.")
                elif choice == "6":
                    self.showWindDown()
                else:
                    self.displayResult("Choose 0 to 6.")
            except ValueError as error:
                self.displayResult(str(error))


if __name__ == "__main__":
    from pathlib import Path
    from data.Json_Storage import Json_Storage
    from sleep.Sleep_Module import Sleep_Module

    storage = Json_Storage(Path(__file__).resolve().parents[1] / "data" / "youthvital.json")
    if storage.loadData():
        Sleep_UI(Sleep_Module(storage)).show()
    else:
        print("Could not open the data file.")
