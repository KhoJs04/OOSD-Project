from datetime import date, time
from data.Json_Storage import Json_Storage
from movement.Movement_Module import Movement_Module


storage = Json_Storage("data/movement_settings_test.json")

if storage.loadData():
    movement = Movement_Module(
        storage,
        stepTarget=10000,
        activeMinutesTarget=60,
        breakMinutes=30
    )

    movement.deleteRecord("CUSTOM001")

    record = {
        "id": "CUSTOM001",
        "date": date.today().isoformat(),
        "steps": 5000,
        "activeMinutes": 30,
        "breakCompleted": True
    }

    print("Added:", movement.addRecord(record))
    print("Points:", movement.calculatePoints(record))
    print("Score:", movement.calculateScore(date.today()))

    print("\nBreak times:")

    for item in movement.generateScheduleBreak(time(9, 0)):
        print(item["time"])

else:
    print("Could not load the test file.")