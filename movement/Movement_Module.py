# Class: Movement_Module
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from copy import deepcopy
from datetime import date, datetime, timedelta
from core.Health_Module import Health_Module


class Movement_Module(Health_Module):
    def __init__(
        self,
        storage,
        stepTarget=5000,
        activeMinutesTarget=30,
        breakMinutes=60
    ):
        if type(stepTarget) is not int or stepTarget <= 0:
            raise ValueError("Step goal must be a whole number above 0.")

        if (
            type(activeMinutesTarget) is not int
            or not 1 <= activeMinutesTarget <= 1440
        ):
            raise ValueError("Active-minute goal must be from 1 to 1440.")

        if (
            type(breakMinutes) is not int
            or not 1 <= breakMinutes <= 1440
        ):
            raise ValueError("Time between breaks must be from 1 to 1440 minutes.")

        super().__init__("movement", "Rise & Active", storage)

        self.__stepTarget = stepTarget
        self.__activeMinutesTarget = activeMinutesTarget
        self.__breakMinutes = breakMinutes
        self.__vitalityPoints = 0

    def validateRecord(self, record):
        if not isinstance(record, dict):
            return False

        recordId = record.get("id")
        steps = record.get("steps")
        minutes = record.get("activeMinutes")
        breakCompleted = record.get("breakCompleted")

        if not isinstance(recordId, str) or not recordId.strip():
            return False

        try:
            recordDate = date.fromisoformat(record.get("date"))
        except (TypeError, ValueError):
            return False

        if recordDate.isoformat() != record.get("date"):
            return False

        if type(steps) is not int or steps < 0:
            return False

        if type(minutes) is not int or not 0 <= minutes <= 1440:
            return False

        if type(breakCompleted) is not bool:
            return False

        return True

    def calculatePoints(self, record):
        if not self.validateRecord(record):
            raise ValueError("Some movement values are invalid.")

        points = 0

        if record["steps"] >= self.__stepTarget:
            points += 10

        if record["activeMinutes"] >= self.__activeMinutesTarget:
            points += 10

        if record["breakCompleted"]:
            points += 5

        self.__vitalityPoints = points
        return points

    def calculateScore(self, day):
        records = self.getRecords(day)

        if not records:
            self._score = 0.0
            return self._score

        record = records[-1]

        stepScore = min(record["steps"] / self.__stepTarget, 1) * 40
        minutesScore = min(
            record["activeMinutes"] / self.__activeMinutesTarget, 1
        ) * 40

        breakScore = 0

        if record["breakCompleted"]:
            breakScore = 20

        self._score = round(stepScore + minutesScore + breakScore, 2)
        return self._score

    def suggestWorkout(self, sleep, food):
        if type(sleep) not in (int, float) or not 1 <= sleep <= 5:
            raise ValueError("Sleep quality must be from 1 to 5.")

        if type(food) not in (int, float) or not 0 <= food <= 100:
            raise ValueError("Food score must be from 0 to 100.")

        if sleep <= 2:
            return "Your sleep was not great. Try an easy 15-minute walk."

        if sleep >= 4 and food >= 70:
            return "Your food and sleep results look good. Try 30 minutes of cardio or strength exercise."

        return "Try a 20-minute walk or some light exercise."

    def getRecommendations(self, context):
        day = context.get("date", date.today())
        selectedDate = day.isoformat()

        sleepSection = self._storage.getSection("sleep")
        foodSection = self._storage.getSection("food")

        sleepQuality = None
        foodScore = None

        for record in sleepSection.get("records", []):
            if record.get("date") == selectedDate:
                sleepQuality = record.get("sleepQuality")

        foodSummary = foodSection.get("dailyResults", {}).get(selectedDate)

        if isinstance(foodSummary, dict):
            foodScore = foodSummary.get("nourishmentScore")
        else:
            for record in foodSection.get("records", []):
                if record.get("date") == selectedDate:
                    foodScore = record.get("nourishmentScore")

        if sleepQuality is None or foodScore is None:
            return ["Add the missing food or sleep record for this date first."]

        try:
            suggestion = self.suggestWorkout(sleepQuality, foodScore)
        except ValueError as error:
            return [str(error)]

        return [suggestion]

    def generateScheduleBreak(self, start):
        breakTime = datetime.combine(date.today(), start)

        activities = [
            ("Desk stretches", 3),
            ("Walk around", 5),
            ("Standing stretches", 3),
            ("Short walk", 5)
        ]

        schedule = []

        for activity, duration in activities:
            breakTime += timedelta(minutes=self.__breakMinutes)
            schedule.append({
                "date": breakTime.date().isoformat(),
                "time": breakTime.strftime("%H:%M"),
                "activity": activity,
                "durationMinutes": duration
            })

        return schedule


    def _saveRecords(self):
        for record in self._records:
            record["points"] = self.calculatePoints(record)

        return super()._saveRecords()
