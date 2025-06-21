
class IViewManager():
    def switch_to_previous_level(self):
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def switch_to_next_level(self):
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def get_current_level(self):
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def check(self, answers : list[str]) -> bool:
        raise NotImplementedError("This method should be overridden by subclasses")