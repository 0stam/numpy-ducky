
class IViewManager():
    def switchToPreviousLevel(self):
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def switchToNextLevel(self):
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def getCurrentLevel(self):
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def check(self, answers : list[str]) -> bool:
        raise NotImplementedError("This method should be overridden by subclasses")