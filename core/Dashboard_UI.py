# Class: Dashboard_UI
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from datetime import date
from core.Module_UI import Module_UI


class Dashboard_UI:
    def __init__(self, moduleUIs, movementSetup=None):
        if len(moduleUIs) != 4:
            raise ValueError("Add Food, Sleep, Movement and Social in order.")

        for moduleUI in moduleUIs:
            if not isinstance(moduleUI, Module_UI):
                raise ValueError("Each module needs Module_UI.")

        self.__menuTitle = "YouthVital Main Menu"
        self.__moduleUIs = list(moduleUIs)
        self.__currentModule = ""
        self.__statusMessage = ""
        self.__movementSetup = movementSetup

    def showDashboard(self):
        while True:
            print("\n**************************************")
            print(f"--- {self.__menuTitle} ---")
            self.showOverallScore()
            print("\n1. Food - Fuel & Nourish")
            print("2. Sleep - Rest & Reset")
            print("3. Movement - Rise & Active")
            print("4. Social - Bond & Connect")
            print("0. Exit")
            print("**************************************")

            choice = input("Choose an option: ").strip()

            if choice == "0":
                self.showMessage("Thanks for using YouthVital!")
                return

            names = {"1": "Food", "2": "Sleep", "3": "Movement", "4": "Social"}

            if choice not in names:
                self.showMessage("Choose one of the listed numbers.")
                continue

            self.openModule(names[choice])

    def openModule(self, name):
        names = ["Food", "Sleep", "Movement", "Social"]

        if name not in names:
            self.showMessage("That module is not in the menu.")
            return

        index = names.index(name)

        if name == "Movement" and self.__movementSetup is not None:
            self.__moduleUIs[index] = self.__movementSetup()
            self.__movementSetup = None

        self.__currentModule = name
        self.__moduleUIs[index].show()
        self.__currentModule = ""

    def showOverallScore(self):
        day = date.today()
        names = ["Food", "Sleep", "Movement", "Social"]
        total = 0.0
        scores = []

        print(f"\n--- Today's Scores: {day.isoformat()} ---")

        for name, moduleUI in zip(names, self.__moduleUIs):
            score = moduleUI.getModuleScore(day)
            scores.append(score)
            print(f"{name}: {score:.2f}/100")
            total += score * 0.25

        print(f"Vitality Score: {total:.2f}/100")
        print("Each module carries 25%.")

        if self.__movementSetup is not None:
            print("Movement uses default targets until you open it and set yours.")

        if all(score == 0 for score in scores):
            print("No scores yet today. Open a module to add today's records.")

    def showMessage(self, text):
        self.__statusMessage = text
        print(self.__statusMessage)
