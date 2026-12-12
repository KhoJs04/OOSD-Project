# Class: Module_UI
# Done by: Kho Jia Sen (110498)
# AI assistance: ChatGPT helped with code suggestions and debugging.

from abc import ABC, abstractmethod


class Module_UI(ABC):
    def __init__(self, screenTitle, module):
        self.__screenTitle = screenTitle
        self._module = module
        self._inputData = {}
        self._statusMessage = ""

    @abstractmethod
    def show(self):
        pass

    @abstractmethod
    def readInput(self):
        pass

    def displayResult(self, text):
        self._statusMessage = text
        print(f"{self.__screenTitle}: {self._statusMessage}")

    def getModuleScore(self, day):
        return self._module.calculateScore(day)