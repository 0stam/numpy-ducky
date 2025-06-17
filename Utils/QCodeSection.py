from Utils.QBetterLabel import QBetterLabel
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QPushButton
from Utils.QInlineEdit import QInlineEdit
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from Constants import Constants
from Utils.QBetterPushButton import QBetterPushButton

class Fragment(QWidget):
    def getWidget(self):
        raise NotImplementedError("This method should be overridden by subclasses.")

class TextFragment(Fragment):
    def __init__(self, text, parent=None):
        super().__init__(parent)
        self.label = QBetterLabel(text, 12, Constants.CODE_FONT_BASE)
        self.label.setTextColor(Constants.CODE_PRIMARY)
        self.label.setBackgroundColor(Constants.CODE_SECONDARY)

    def getWidget(self):
        return self.label

class InputFragment(Fragment):
    def __init__(self, answer: str, parent=None):
        super().__init__(parent)
        self.input = QInlineEdit(answer, parent=parent)

        self.input.setHighlightedColors(Constants.CODE_INPUT_TEXT_HIGHLIGHT_BACKGROUND, Constants.CODE_INPUT_TEXT_HIGHLIGHT)

        style = self.input.styleSheet()
        self.input.setStyleSheet(style + "background-color: #ffffff; color:#000;")

    def getWidget(self):
        return self.input



class QCodeSection(QWidget):
    class NumberedWidget(QWidget):
        def __init__(self, howMany, parent=None):
            super().__init__(parent)

            self.howMany = howMany
            self.setStyleSheet(f"background-color: {Constants.CODE_PRIMARY};") 

            self.layout = QVBoxLayout(self)
            self.layout.setSpacing(0)
            self.layout.setContentsMargins(5, 5, 5, 5)

            self.labels = []
            for i in range(howMany):
                label = QBetterLabel(str(i + 1), 12)
                label.setStyleSheet(f"color: {Constants.CODE_SECONDARY};")
                self.labels.append(label)
                self.layout.addWidget(label, alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        
        def paintEvent(self, event):
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor(Constants.CODE_PRIMARY))
            super().paintEvent(event)

    class CodeLayout(QVBoxLayout):
        def __init__(self, fragmentedText, parent=None):
            super().__init__(parent)
            self.setSpacing(0)
            self.setContentsMargins(5,2,5,0)
            self.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignLeft)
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
        self.setStyleSheet(f"background-color: {Constants.CODE_PRIMARY};")

        self.leftLayout = QCodeSection.NumberedWidget(len(fragmentedCodeText)+2, parent)

        self.rightLayout = QVBoxLayout()
        self.rightLayout.setContentsMargins(0, 0, 0, 0)
        self.rightLayout.setSpacing(0)
        self.rightLayout.addLayout(QCodeSection.CodeLayout(fragmentedCodeText, parent))

        self.nextButton = QBetterPushButton("Next")
        self.rightLayout.addWidget(self.nextButton, alignment=Qt.AlignRight | Qt.AlignBottom)
        self.nextButton.setBackgroundColor(Constants.NEXT_BUTTON_COLOR)

        self.mainLayout = QHBoxLayout()
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setSpacing(0)
        self.mainLayout.addWidget(self.leftLayout)

        
        self.mainLayout.addLayout(self.rightLayout)
        self.setLayout(self.mainLayout)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(Constants.CODE_SECONDARY))
        super().paintEvent(event)
