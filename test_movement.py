from datetime import date, time
from data.Json_Storage import Json_Storage
from movement.Movement_Module import Movement_Module


storage = Json_Storage("data/movement_test.json")

if storage.loadData():
    movement = Movement_Module(storage)
    today = date.today()

    # Remove the previous sample before repeating this test.
    movement.deleteRecord("M001")

    record = {
        "id": "M001",
        "date": today.isoformat(),
        "steps": 5000,
        "activeMinutes": 30,
        "breakCompleted": True
    }

    print("Added:", movement.addRecord(record))

    print(
        "Duplicate rejected:",
        movement.addRecord(record) is False
    )

    batchRecord = record.copy()
    batchRecord["id"] = "M002"

    print(
        "Duplicate batch rejected:",
        movement.addRecords(
            [batchRecord, batchRecord.copy()]
        ) is False
    )

    print("Points:", movement.calculatePoints(record))
    print("Score:", movement.calculateScore(today))

    print("\nBreak schedule:")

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

    print("\nShared test data saved:", storage.saveData())

    recommendations = movement.getRecommendations({"date": today})

    for suggestion in recommendations:
        print("Workout:", suggestion)

    # Reload the saved data using new objects.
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

else:
    print("Could not load the test file.")