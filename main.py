# File: main.py
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from data.Json_Storage import Json_Storage
from core.Dashboard_UI import Dashboard_UI
from food.Food_Module import Food_Module
from food.Food_UI import Food_UI
from sleep.Sleep_Module import Sleep_Module
from sleep.Sleep_UI import Sleep_UI
from movement.Movement_Module import Movement_Module
from movement.Movement_UI import Movement_UI
from social.Social_Module import Social_Module
from social.Social_UI import Social_UI


def createMovementUI(storage):
    print("\n--- Set Your Movement Targets ---")
    print("Press Enter to use a default value.")

    while True:
        try:
            stepTarget = int(
                input("Daily step target [5000]: ").strip() or "5000"
            )

            activeMinutesTarget = int(
                input("Daily active-minute target [30]: ").strip() or "30"
            )

            breakMinutes = int(
                input("Minutes between breaks [60]: ").strip() or "60"
            )

            movement = Movement_Module(
                storage,
                stepTarget=stepTarget,
                activeMinutesTarget=activeMinutesTarget,
                breakMinutes=breakMinutes
            )

            return Movement_UI(movement)

        except ValueError:
            print(
                "Enter a positive whole-number step target. "
                "Minute values must be between 1 and 1440."
            )


def main():
    storage = Json_Storage("data/youthvital.json")

    if not storage.loadData():
        print("Could not load the data file.")
        return

    try:
        food = Food_Module(storage)
    except ValueError as error:
        print(f"Could not open Food: {error}")
        return
    foodUI = Food_UI(food)

    try:
        sleep = Sleep_Module(storage)
    except ValueError as error:
        print(f"Could not open Sleep: {error}")
        return
    sleepUI = Sleep_UI(sleep)

    try:
        social = Social_Module(storage)
    except ValueError as error:
        print(f"Could not open Social: {error}")
        return
    socialUI = Social_UI(social)

    movement = Movement_Module(storage)
    movementUI = Movement_UI(movement)

    def setupMovement():
        return createMovementUI(storage)

    dashboard = Dashboard_UI(
        [foodUI, sleepUI, movementUI, socialUI],
        movementSetup=setupMovement
    )
    dashboard.showDashboard()


if __name__ == "__main__":
    main()
