
class IViewManager():
    def change_level(self, idx: int) -> None:
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def on_level_selected(self, level: int) -> None:
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def on_previous_level_clicked(self) -> None:
        raise NotImplementedError("This method should be overridden by subclasses")
    
    def on_next_level_clicked(self) -> None:
        raise NotImplementedError("This method should be overridden by subclasses")

    def on_code_submitted(self, answers: list[str]) -> None:
        raise NotImplementedError("This method should be overridden by subclasses")