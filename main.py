from data.Json_Storage import Json_Storage
from movement.Movement_Module import Movement_Module
from movement.Movement_UI import Movement_UI


def main():
    storage = Json_Storage("data/youthvital.json")

    if not storage.loadData():
        print("Could not load the data file. Check its JSON contents.")
        return

    print("--- Set Your Movement Targets Plan ---")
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

            break

        except ValueError:
            print(
                "Enter a positive whole-number step target. "
                "Minute values must be between 1 and 1440."
            )

    movementUI = Movement_UI(movement)
    movementUI.show()


if __name__ == "__main__":
    main()