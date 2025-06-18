
class ILevel:

    """
    This returns HTML description of the level.
    You can use:
    - ul/li
    - br
    - pre code
    It's kinda great:)
    """
    def getLevelDescriptionHTML(self) -> str:
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def getCodeTask(self):
        raise NotImplementedError("This method should be overridden by subclasses.")