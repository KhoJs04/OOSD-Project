# Class: Food_Module
# Done by: Muhammad Haziq Hawwas bin Saharuddin (111106)


import uuid
from copy import deepcopy
from datetime import date, datetime, timedelta
from math import isfinite
from core.Health_Module import Health_Module


_SCORE_RULE = "wholesome_ratio_v1"

# Estimated preparation times for this project's example catalogue.
_MEAL_IDEAS = [
    (1, "Fruit and milk", "use ready-to-eat fruit and milk"),
    (3, "Yogurt with fruit", "add chopped fruit to plain yogurt"),
    (5, "Banana sandwich", "use wholemeal bread, banana and peanut butter"),
    (10, "Egg-and-veg noodles", "add an egg and vegetables to plain noodles"),
    (15, "Veg omelette and toast", "use eggs, vegetables and bread"),
    (20, "Rice with egg and vegetables", "use rice, an egg and vegetables")
]


class Food_Module(Health_Module):
    def __init__(self, storage, waterIntakeMl=1800.0,
                 sugarAlertLimit=2, prepTimeMinutes=20):
        if (type(waterIntakeMl) not in (int, float)
                or not isfinite(waterIntakeMl)
                or not 0 < waterIntakeMl <= 10000):
            raise ValueError("Enter a water goal above 0 and up to 10000 ml.")
        if type(sugarAlertLimit) is not int or sugarAlertLimit < 1:
            raise ValueError("Use a whole number above 0 for the sugar warning limit.")
        if type(prepTimeMinutes) is not int or not 1 <= prepTimeMinutes <= 120:
            raise ValueError("Enter a meal prep time from 1 to 120 minutes.")

        super().__init__("food", "Fuel & Nourish", storage)
        # Kept under the existing diagram name; this attribute stores the target.
        self.__waterIntakeMl = float(waterIntakeMl)
        self.__mealTags = ["healthy", "balanced", "oily", "sugary"]
        self.__sugarAlertLimit = sugarAlertLimit
        self.__prepTimeMinutes = prepTimeMinutes

        for record in self._records:
            if not self.validateRecord(record):
                raise ValueError("Some saved food data is invalid. Check your data file.")

        # Refresh older computed results while keeping the raw entries.
        section = storage.getSection("food")
        if section and (
            section.get("scoreRule") != _SCORE_RULE
            or section.get("dailyResults") != self._buildDailyResults()
        ):
            if not self._saveRecords():
                raise ValueError("Could not update your saved food results.")

    def getMealTags(self):
        return self.__mealTags.copy()

    def getPrepTimeMinutes(self):
        return self.__prepTimeMinutes

    def logMeal(self, tag, day, mealTime=None):
        if not isinstance(tag, str) or type(day) is not date:
            return False
        if mealTime is None and day == date.today():
            mealTime = datetime.now().strftime("%H:%M")
        return self.addRecord({
            "id": "meal-" + uuid.uuid4().hex[:8],
            "date": day.isoformat(),
            "type": "meal",
            "tag": tag.strip().lower(),
            "mealTime": mealTime
        })

    def setWaterIntake(self, day, ml):
        if type(day) is not date:
            return False
        recordId = "water-" + day.isoformat()
        for record in self._records:
            if record.get("id") == recordId:
                return self.updateRecord(recordId, {"ml": ml})
        return self.addRecord({
            "id": recordId, "date": day.isoformat(), "type": "water", "ml": ml
        })

    def _recordsofType(self, day, recordType):
        result = []
        for record in self.getRecords(day):
            if record.get("type") == recordType:
                result.append(record)
        return result

    def _waterTotal(self, day):
        total = 0.0
        for record in self._recordsofType(day, "water"):
            total += record["ml"]
        return total

    def getDailyResult(self, day):
        if type(day) is not date:
            raise ValueError("Enter a valid date.")
        meals = self._recordsofType(day, "meal")
        wholesome = 0
        # Project grouping: healthy/balanced are wholesome;
        # oily/sugary are the processed categories.
        for meal in meals:
            if meal["tag"] in ["healthy", "balanced"]:
                wholesome += 1
        nourishmentScore = None
        if meals:
            nourishmentScore = round(wholesome / len(meals) * 100, 2)
        foodScore = 0.0
        if nourishmentScore is not None:
            foodScore = nourishmentScore
        return {
            "date": day.isoformat(),
            "nourishmentScore": nourishmentScore,
            "foodScore": foodScore,
            "waterIntakeMl": self._waterTotal(day),
            "waterTargetMl": self.__waterIntakeMl,
            "wholesomeMeals": wholesome,
            "processedMeals": len(meals) - wholesome,
            "mealCount": len(meals)
        }

    def calculateScore(self, day):
        self._score = self.getDailyResult(day)["foodScore"]
        return self._score

    def getRecommendations(self, context):
        if not isinstance(context, dict):
            raise ValueError("Meal details must be a dictionary.")
        day = context.get("date", context.get("day", date.today()))
        if type(day) is not date:
            raise ValueError("Enter a valid date.")
        minutes = context.get("prepTimeMinutes", self.__prepTimeMinutes)
        if type(minutes) is not int or not 1 <= minutes <= 120:
            raise ValueError("Enter a whole number from 1 to 120 minutes.")
        self.__prepTimeMinutes = minutes
        availableIdeas = []
        for prep, name, ingredients in _MEAL_IDEAS:
            if prep <= minutes:
                availableIdeas.append(
                    f"{name} (about {prep} min): {ingredients}."
                )
        tips = ["Here are some meal ideas:"]
        tips.extend(availableIdeas[-3:])
        waterTotal = self._waterTotal(day)
        if waterTotal < self.__waterIntakeMl:
            remaining = self.__waterIntakeMl - waterTotal
            tips.append(f"Water left for your goal: {remaining:g} ml.")
        return tips

    def predictEnergyCrash(self, day):
        if type(day) is not date:
            raise ValueError("Enter a valid date.")
        sugary = []
        for meal in self._recordsofType(day, "meal"):
            if meal["tag"] == "sugary":
                sugary.append(meal)
        if not sugary:
            return "No sugary entries for this day."
        if len(sugary) < self.__sugarAlertLimit:
            return (
                f"Sugary entries: {len(sugary)}. "
                f"The sugar warning starts at {self.__sugarAlertLimit}."
            )
        mealTimes = []
        for meal in sugary:
            if not meal.get("mealTime"):
                return (
                    "Sugar warning. Edit your sugary entries and add their times "
                    "first."
                )
            loggedTime = datetime.strptime(meal["mealTime"], "%H:%M").time()
            mealTimes.append(datetime.combine(day, loggedTime))
        latestMeal = max(mealTimes)
        # Demonstration rule for this assignment, not a measured forecast.
        start = latestMeal + timedelta(hours=2)
        end = latestMeal + timedelta(hours=3)
        return (
            "Sugar warning. Possible energy dip: "
            f"{start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M}.\n"
            "Simple project estimate: last sugary meal time + 2-3 hours."
        )

    def validateRecord(self, record):
        if not isinstance(record, dict):
            return False
        recordId = record.get("id")
        if not isinstance(recordId, str) or not recordId.strip():
            return False
        try:
            recordDate = date.fromisoformat(record.get("date"))
        except (TypeError, ValueError):
            return False
        if recordDate.isoformat() != record.get("date"):
            return False
        if record.get("type") == "meal":
            if record.get("tag") not in self.__mealTags:
                return False
            mealTime = record.get("mealTime")
            if mealTime is not None:
                if not isinstance(mealTime, str):
                    return False
                try:
                    parsed = datetime.strptime(mealTime, "%H:%M")
                except ValueError:
                    return False
                if parsed.strftime("%H:%M") != mealTime:
                    return False
            return True
        if record.get("type") == "water":
            ml = record.get("ml")
            return (
                type(ml) in (int, float)
                and isfinite(ml)
                and 0 <= ml <= 10000
            )
        return False

    def _buildDailyResults(self):
        results = {}
        for record in self._records:
            selectedDate = record["date"]
            if selectedDate not in results:
                results[selectedDate] = self.getDailyResult(
                    date.fromisoformat(selectedDate)
                )
        return results

    def _saveRecords(self):
        oldSection = self._storage.getSection("food")
        newSection = deepcopy(oldSection)
        newSection["records"] = deepcopy(self._records)
        newSection["dailyResults"] = self._buildDailyResults()
        newSection["scoreRule"] = _SCORE_RULE
        self._storage.setSection("food", newSection)
        if self._storage.saveData():
            return True
        self._records = deepcopy(oldSection.get("records", []))
        self._storage.setSection("food", oldSection)
        return False
