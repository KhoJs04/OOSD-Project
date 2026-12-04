#This is a test file for json storage(movement) data.

from data.Json_Storage import Json_Storage

storage = Json_Storage("data/youthvital_test.json")

print("Loaded:", storage.loadData())

storage.setSection("movement", {
    "steps": 3000,
    "activeMinutes": 20
})

print("Movement:", storage.getSection("movement"))
print("Saved:", storage.saveData())