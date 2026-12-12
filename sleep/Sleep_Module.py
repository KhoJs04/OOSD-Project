# Class: Sleep_Module
#Done by: Slyvester Jubin Anak Reynold (108536)
# AI assistance: ChatGPT helped with code suggestions and debugging.

import datetime
from functools import singledispatchmethod
from core.Health_Module import Health_Module


def minutes(clock):
    """Convert a 24-hour clock time to minutes after midnight."""
    if not isinstance(clock, str):
        raise ValueError("Enter a time like 23:00.")
    try:
        time = datetime.datetime.strptime(clock, "%H:%M")
    except ValueError:
        raise ValueError("Enter a time like 23:00.") from None
    return time.hour * 60 + time.minute


def hours_between(bedtime, wake):
    elapsed = (minutes(wake) - minutes(bedtime)) % 1440  # Handles midnight.
    if elapsed == 0:
        raise ValueError("Bedtime and wake time must differ.")
    return round(elapsed / 60, 4)


class Sleep_Module(Health_Module):
    def __init__(self, storage):
        super().__init__("sleep", "Rest & Reset", storage)
        settings = storage.getSection("sleep").get("settings", {})
        if not isinstance(settings, dict):
            raise ValueError("Check the saved Sleep settings in the JSON file.")
        self.__targetBedtime = settings.get("targetBedtime", "23:00")
        self.__targetHours = settings.get("targetHours", 8)
        self.__bufferMinutes = settings.get("bufferMinutes", 30)
        self.__routines = {"journal": "Write one good thing from today and one plan for tomorrow.",
                           "stretch": "Do some gentle stretches.", "quiet": "Sit quietly away from screens."}
        self._validateGoals(self.__targetBedtime, self.__targetHours, self.__bufferMinutes)

        if not isinstance(self._records, list):
            raise ValueError("Saved Sleep records must be a list.")
        usedIds = []
        for record in self._records:
            if not self.validateRecord(record) or record["id"] in usedIds:
                raise ValueError("Check the saved Sleep records in the JSON file.")
            usedIds.append(record["id"])

    def getGoals(self):
        return dict(targetBedtime=self.__targetBedtime, targetHours=self.__targetHours, bufferMinutes=self.__bufferMinutes)

    def _validateGoals(self, bedtime, hours, buffer):
        minutes(bedtime)
        if type(hours) not in (int, float) or not 0 < hours <= 24:
            raise ValueError("Target hours must be above 0 and at most 24.")
        if type(buffer) is not int or not 0 <= buffer <= 180:
            raise ValueError("Enter a screen-free buffer from 0 to 180 minutes.")

    def setGoals(self, bedtime, hours, buffer):
        self._validateGoals(bedtime, hours, buffer)
        bedtime = f"{minutes(bedtime) // 60:02d}:{minutes(bedtime) % 60:02d}"
        goals = {"targetBedtime": bedtime, "targetHours": hours, "bufferMinutes": buffer}
        old = self._storage.getSection("sleep")
        self._storage.setSection("sleep", {**old, "settings": goals})
        if not self._storage.saveData():
            self._storage.setSection("sleep", old)
            raise ValueError("Could not save goals.")
        self.__targetBedtime, self.__targetHours, self.__bufferMinutes = bedtime, hours, buffer

    def modifyTargetBedtime(self, bedtime):
        self.setGoals(bedtime, self.__targetHours, self.__bufferMinutes)

    def curfew(self):
        start = (minutes(self.__targetBedtime) - self.__bufferMinutes) % 1440
        return f"{start // 60:02d}:{start % 60:02d}"

    def validateRecord(self, record):
        if not isinstance(record, dict):
            return False
        try:
            day = datetime.date.fromisoformat(record["date"])
            hours, quality = record["hoursSlept"], record["sleepQuality"]
            if record["date"] != day.isoformat() or record["id"] != "sleep-" + str(day):
                return False
            if type(hours) not in (int, float) or not 0 < hours <= 24:
                return False
            if type(quality) is not int or not 1 <= quality <= 5:
                return False
            if type(record["targetHours"]) not in (int, float) or not 0 < record["targetHours"] <= 24:
                return False
            self._validateGoals(record["targetBedtime"], record["targetHours"], record["bufferMinutes"])
            if record["bedtime"] is None:
                return record["wakeTime"] is None and record["screenFree"] is None
            return type(record["screenFree"]) is bool and hours == hours_between(record["bedtime"], record["wakeTime"])
        except (KeyError, TypeError, ValueError):
            return False

    def _saveNight(self, day, hours, quality, bedtime=None, wake=None, screenFree=None):
        if day is None:
            day = datetime.date.today()
        if type(day) is not datetime.date:
            raise ValueError("Choose a valid wake date.")
        record = dict(self.getGoals(), id="sleep-" + str(day), date=str(day), hoursSlept=hours,
                      sleepQuality=quality, bedtime=bedtime, wakeTime=wake, screenFree=screenFree)
        if not self.addRecord(record):
            raise ValueError("Check the input. If this wake date already exists, choose Edit.")
        return record

    @singledispatchmethod
    def logSleep(self, hours, quality, *, day=None):
        return self._saveNight(day, hours, quality)

    @logSleep.register(str)
    def _logTimes(self, bedtime, wakeTime, quality, screenFree, *, day=None):
        return self._saveNight(day, hours_between(bedtime, wakeTime), quality, bedtime, wakeTime, screenFree)

    def editNight(self, day, bedtime, wakeTime, quality, screenFree):
        changes = dict(bedtime=bedtime, wakeTime=wakeTime, hoursSlept=hours_between(bedtime, wakeTime),
                       sleepQuality=quality, screenFree=screenFree)
        return self.updateRecord("sleep-" + str(day), changes)

    def deleteSleepLog(self, logId):
        return self.deleteRecord(logId)

    def checkScreenFree(self, record):
        return record["screenFree"] is True

    def calculateSleepDebt(self, days=7, *, end=None):
        if end is None:
            end = datetime.date.today()
        if type(end) is not datetime.date:
            raise ValueError("Choose a valid end date.")
        if type(days) is not int or not 1 <= days <= end.toordinal():
            raise ValueError("Choose a valid number of days above 0.")
        start = end - datetime.timedelta(days=days - 1)
        debt = 0
        for night in self._records:
            if start <= datetime.date.fromisoformat(night["date"]) <= end:
                debt += max(0, night["targetHours"] - night["hoursSlept"])
        return round(debt, 2)

    def calculateScore(self, day):
        nights = self.getRecords(day)
        if not nights:
            self._score = 0.0
            return self._score
        night = nights[0]
        duration = min(night["hoursSlept"] / night["targetHours"], 1)
        self._score = round(50 * duration + 10 * night["sleepQuality"], 2)
        return self._score

    def generateWindDownRoutine(self, preference):
        if preference not in self.__routines:
            raise ValueError("Choose journal, stretch or quiet.")
        return ["5-minute offline routine: " + self.__routines[preference]]

    def getRecommendations(self, context):
        return self.generateWindDownRoutine(context.get("preference", "quiet"))
