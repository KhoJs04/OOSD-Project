from core.Health_Module import Health_Module
class Food_Module(Health_Module):
  def __init__(self,storage,waterIntakeMl=1800.0,sugarAlertLimits=2,prepTimeMinutes=20.0)
  super(). __init__ ("food","Food Module",storage)

  self.__waterIntakeMl=waterIntakeMl
  self.__mealTags=[healthy,balanced,oily,sugary]
  self.__sugarAlertLimits=sugarAlertLimits
  self.__prepTimeMinutes=prepTimeMinutes

  def calculateScore(self, day):
        pass

    def getRecommendations(self, context):
        pass

    def validateRecord(self, record):
        pass
    
