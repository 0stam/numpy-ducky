from model.ILevel import ILevel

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
