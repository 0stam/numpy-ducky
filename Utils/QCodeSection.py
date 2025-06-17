from Utils.QBetterLabel import QBetterLabel
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from Utils.QInlineEdit import QInlineEdit
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette

class Fragment(QWidget):
    def getWidget(self):
        raise NotImplementedError("This method should be overridden by subclasses.")

class TextFragment(Fragment):
    def __init__(self, text, parent=None):
        super().__init__(parent)
        self.label = QBetterLabel(text)
        style = self.label.styleSheet()
        self.label.setStyleSheet(style + "background-color: #E0E0E0; color:#999999;")

    def getWidget(self):
        return self.label

class InputFragment(Fragment):
    def __init__(self, answer: str, parent=None):
        super().__init__(parent)
        self.input = QInlineEdit(answer, parent=parent)
        style = self.input.styleSheet()

        pal = self.input.palette()
        pal.setColor(QPalette.All, QPalette.Highlight, QColor("#D7AC00"))
        self.input.setPalette(pal)

        self.input.setStyleSheet(style + "background-color: #ffffff; color:#000;")

    def getWidget(self):
        return self.input



class QCodeSection(QWidget):
    class NumberedWidget(QWidget):
        def __init__(self, howMany, parent=None):
            super().__init__(parent)

            self.howMany = howMany
            self.setContentsMargins(5, 5, 5, 5)
            self.setStyleSheet("background-color: #999999;")  # szare tło całego widgetu

            self.layout = QVBoxLayout(self)
            self.layout.setSpacing(0)
            self.layout.setContentsMargins(0, 0, 0, 0)

            self.labels = []
            for i in range(howMany):
                label = QBetterLabel(str(i + 1), 12)
                label.setStyleSheet("color: #E0E0E0;")
                self.labels.append(label)
                self.layout.addWidget(label)
        
        def paintEvent(self, event):
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor("#999999"))
            super().paintEvent(event)

    class CodeLayout(QVBoxLayout):
        def __init__(self, fragmentedText, parent=None):
            super().__init__(parent)
            self.setSpacing(0)
            self.setContentsMargins(5,5,5,5)
            self.setAlignment(Qt.AlignTop | Qt.AlignLeft)
            for line in fragmentedText:
                layout = QHBoxLayout()
                layout.setAlignment(Qt.AlignLeft)
                for fragment in line:
                    layout.addWidget(fragment.getWidget())
                layout.addStretch()
                self.addLayout(layout)


    def __init__(self, parent=None):
        super().__init__(parent)

        fragmentedCodeText = [[
            TextFragment("How many is 2 + 2?", parent),
            InputFragment("4", parent),
            TextFragment(". That's some real stuff")],[
            TextFragment("\nYou can add more fragments as needed."),
            InputFragment("Another input", parent)
            ]
        ]
        self.setStyleSheet("background-color: #999999;")

        self.leftLayout = QCodeSection.NumberedWidget(len(fragmentedCodeText)+2, parent)

        self.rightLayout =  QCodeSection.CodeLayout(fragmentedCodeText, parent)

        self.mainLayout = QHBoxLayout()
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setSpacing(0)
        self.mainLayout.addWidget(self.leftLayout)
        self.mainLayout.addLayout(self.rightLayout)
        self.setLayout(self.mainLayout)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#E0E0E0"))
        super().paintEvent(event)
