from data.Json_Storage import Json_Storage
from food.Food_Module import Food_Module
from food.Food_UI import Food_UI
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
        print("Could not load the data file. Check its JSON contents.")
        return

    try:
        food = Food_Module(storage)
    except ValueError as error:
        print(f"Could not open Food: {error}")
        return
    foodUI = Food_UI(food)

    social = Social_Module(storage)
    socialUI = Social_UI(social)

    movementUI = None

    while True:
        print("\n**************************************")
        print("--- YouthVital Main Menu ---")
        print("1. Food - Fuel & Nourish")
        print("2. Sleep - Rest & Reset")
        print("3. Movement - Rise & Active")
        print("4. Social - Bond & Connect")
        print("0. Exit")
        print("**************************************")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            foodUI.show()

        elif choice == "2":
            print("Sleep is not available yet.")

        elif choice == "3":
            if movementUI is None:
                movementUI = createMovementUI(storage)

            movementUI.show()

        elif choice == "4":
            socialUI.show()

        elif choice == "0":
            print("Thanks for using YouthVital!")
            return

        else:
            print("Choose one of the listed menu numbers.")


if __name__ == "__main__":
    main()
