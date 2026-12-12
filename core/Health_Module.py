# Class: Health_Module
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from abc import ABC, abstractmethod
from copy import deepcopy
from functools import singledispatchmethod

class Health_Module(ABC):
    def __init__(self, moduleId, moduleName, storage):
        self.__moduleId = moduleId
        self.__moduleName = moduleName
        self._storage = storage
        self._records = storage.getSection(moduleId).get("records", [])
        self._score = 0.0

    @abstractmethod
    def calculateScore(self, day):
        pass

    @abstractmethod
    def getRecommendations(self, context):
        pass

    @abstractmethod
    def validateRecord(self, record):
        pass

    def addRecord(self, record):
        if not isinstance(record, dict):
            return False

        recordId = record.get("id")

        if not isinstance(recordId, str) or not recordId.strip():
            return False

        for existingRecord in self._records:
            if existingRecord.get("id") == recordId:
                return False

        if not self.validateRecord(record):
            return False

        self._records.append(deepcopy(record))
        return self._saveRecords()

    def addRecords(self, records):
        if not isinstance(records, list) or not records:
            return False

        usedIds = []

        for existingRecord in self._records:
            usedIds.append(existingRecord.get("id"))

        for record in records:
            if not isinstance(record, dict):
                return False

            recordId = record.get("id")

            if not isinstance(recordId, str) or not recordId.strip():
                return False

            if recordId in usedIds:
                return False

            if not self.validateRecord(record):
                return False

            usedIds.append(recordId)

        self._records.extend(deepcopy(records))
        return self._saveRecords()

    @singledispatchmethod
    def updateRecord(self, id, data):
        return False

    @updateRecord.register(str)
    def _updateOneRecord(self, id, data):
        if not isinstance(data, dict):
            return False

        if "id" in data:
            return False

        for index, record in enumerate(self._records):
            if record.get("id") == id:
                updatedRecord = deepcopy(record)
                updatedRecord.update(deepcopy(data))

                if not self.validateRecord(updatedRecord):
                    return False

                self._records[index] = updatedRecord
                return self._saveRecords()

        return False

    @updateRecord.register(list)
    def _updateManyRecords(self, ids, data):
        if not ids or not isinstance(data, dict):
            return False

        if "id" in data:
            return False

        updatedRecords = deepcopy(self._records)

        for id in ids:
            if not isinstance(id, str):
                return False

            found = False

            for record in updatedRecords:
                if record.get("id") == id:
                    record.update(deepcopy(data))

                    if not self.validateRecord(record):
                        return False

                    found = True
                    break

            if not found:
                return False

        self._records = updatedRecords
        return self._saveRecords()

    @singledispatchmethod
    def deleteRecord(self, id):
        return False

    @deleteRecord.register(str)
    def _deleteOneRecord(self, id):
        for index, record in enumerate(self._records):
            if record.get("id") == id:
                del self._records[index]
                return self._saveRecords()

        return False

    @deleteRecord.register(list)
    def _deleteManyRecords(self, ids):
        if not ids:
            return False

        for id in ids:
            if not isinstance(id, str):
                return False

            found = False

            for record in self._records:
                if record.get("id") == id:
                    found = True
                    break

            if not found:
                return False

        remainingRecords = []

        for record in self._records:
            if record.get("id") not in ids:
                remainingRecords.append(record)

        self._records = remainingRecords
        return self._saveRecords()

    def getRecords(self, day):
        matchingRecords = []

        for record in self._records:
            if record.get("date") == day.isoformat():
                matchingRecords.append(deepcopy(record))

        return matchingRecords

    def getAllRecords(self):
        return deepcopy(self._records)

    @staticmethod
    def overallScore(modules, day):
        if len(modules) != 4:
            raise ValueError("Provide all four health modules.")

        total = 0.0

        for module in modules:
            total += module.calculateScore(day) * 0.25

        return round(total, 2)

    def _saveRecords(self):
        oldSection = self._storage.getSection(self.__moduleId)

        newSection = deepcopy(oldSection)
        newSection["records"] = deepcopy(self._records)

        self._storage.setSection(self.__moduleId, newSection)

        if self._storage.saveData():
            return True

        self._records = deepcopy(oldSection.get("records", []))
        self._storage.setSection(self.__moduleId, oldSection)
        return False
