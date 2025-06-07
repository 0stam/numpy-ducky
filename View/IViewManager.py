
class IViewManager():
    def switchToPreviousView():
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def switchToNextView():
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def getCurrentLevel():
        raise NotImplementedError("This method should be overridden by subclasses")