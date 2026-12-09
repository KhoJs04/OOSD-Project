import uuid
from datetime import date

from core.Health_Module import Health_Module

TAG_SCORES = {"healthy": 1.0, "balanced": 0.7, "oily": 0.3, "sugary": 0.2}

class Food_Module(Health_Module):
  def __init__(self,storage,waterIntakeMl=1800.0,sugarAlertLimits=2,prepTimeMinutes=20.0)
  super(). __init__ ("food","Food Module",storage)

  if waterIntakeLimits <= 0 or sugarAlertLimits < 1 or prepTimeMinutes < 1:
    raise ValueError("Settings must be positive.")

  self.__waterIntakeMl=float(waterIntakeMl)
  self.__mealTags=list(TAG_SCORES)
  self.__sugarAlertLimits=sugarAlertLimits
  self.__prepTimeMinutes=prepTimeMinutes

def getMealTags(self):
  return list (self.__mealTags)

  
    
