# Class: Json_Storage
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

import json
from datetime import datetime
from copy import deepcopy

class Json_Storage:
    def __init__(self, filepath):
        self.__filepath = filepath
        self.__data = {}
        self.__isLoaded = False
        self.__lastSaved = None

    def loadData(self):
        self.__isLoaded = False
        try:
            with open(self.__filepath, "r", encoding="utf-8") as file:
                data = json.load(file)

        except FileNotFoundError:
            data = {}

        except (json.JSONDecodeError, OSError):
            return False

        if not isinstance(data, dict):
            return False

        self.__data = data
        self.__isLoaded = True
        return True

    def saveData(self):
        if not self.__isLoaded:
            return False

        try:
            with open(self.__filepath, "w", encoding="utf-8") as file:
                json.dump(self.__data, file, indent=4)

        except (OSError, TypeError, ValueError):
            return False

        self.__lastSaved = datetime.now()
        return True

    def getSection(self, key):
        section = self.__data.get(key, {})

        if not isinstance(section, dict):
            raise ValueError("The section must be a dictionary.")

        return deepcopy(section)

    def setSection(self,key, data):
        if not self.__isLoaded:
            raise RuntimeError("Load the data first.")

        if not isinstance(key, str) or not key:
            raise ValueError("The Section key must be a non-empty string.")

        if not isinstance(data, dict):
            raise ValueError("The Section data must be a dictionary.")

        self.__data[key] = deepcopy(data)