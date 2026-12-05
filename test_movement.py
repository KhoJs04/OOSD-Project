from datetime import date, time
from data.Json_Storage import Json_Storage
from movement.Movement_Module import Movement_Module


storage = Json_Storage("data/movement_test.json")

if storage.loadData():
    movement = Movement_Module(storage)
    today = date.today()

    # Remove the previous sample if this test is repeated.
    movement.deleteRecord("M001")

    record = {
        "id": "M001",
        "date": today.isoformat(),
        "steps": 5000,
        "activeMinutes": 30,
        "breakCompleted": True
    }

    print("Added:", movement.addRecord(record))
    print("Points:", movement.calculatePoints(record))
    print("Score:", movement.calculateScore(today))
    print("\nBreak schedule:")
    foodRecord = {
        "date": today.isoformat(),
        "nourishmentScore": 80
    }

    sleepRecord = {
        "date": today.isoformat(),
        "sleepQuality": 4
    }

    storage.setSection("food", {"records": [foodRecord]})
    storage.setSection("sleep", {"records": [sleepRecord]})

    print("Shared test data saved:", storage.saveData())

    recommendations = movement.getRecommendations({"date": today})

    for suggestion in recommendations:
        print("Workout:", suggestion)    

    schedule = movement.generateScheduleBreak(time(9, 0))

    for item in schedule:
        print(
            item["time"],
            "-",
            item["activity"],
            "-",
            item["durationMinutes"],
            "minutes"
        )    

    # Open the file again to check that saving worked.
    reopenedStorage = Json_Storage("data/movement_test.json")

    if reopenedStorage.loadData():
        reopenedMovement = Movement_Module(reopenedStorage)

        expectedRecord = record.copy()
        expectedRecord["points"] = 25

        print(
            "Record restored:",
            reopenedMovement.getRecords(today) == [expectedRecord]
        )
    else:
        print("Could not reload the test file.")