from model.ILevel import ILevel
from utils.QCodeSection import TextFragment, InputFragment

class LevelExample(ILevel):
    def getLevelDescriptionHTML(self) -> str:
        return """
        <ul>
            <li>Example Level</li>
            <li>Contains basic elements</li>
            <li>Use this as a template for new levels</li>
        </ul>
        <pre><code>def example_function():
    pass</code></pre>
        """
    
    def getCodeTask(self):
        return [
            [
                TextFragment("How many is 2 + 2?"),
                InputFragment("4"),
                TextFragment(". That's some real stuff")
            ],
            [
                TextFragment("\nYou can add more fragments as needed."),
                InputFragment("Another input")
            ]
        ]
