from utils.QBetterLabel import QBetterLabel
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QPushButton
from utils.QInlineEdit import QInlineEdit
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from constants import Constants
from utils.QBetterPushButton import QBetterPushButton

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

            self.inputFragments = []

            for line in fragmentedText:
                layout = QHBoxLayout()
                layout.setAlignment(Qt.AlignLeft)
                
                for fragment in line:
                    layout.addWidget(fragment.getWidget())
                    if isinstance(fragment, InputFragment):
                        self.inputFragments.append(fragment.getWidget()) #order is imporrtant, that's why we don't look for input fields in children
                layout.addStretch()
                
                self.addLayout(layout)

        def getAnswers(self):
            answers = []
            for inputFieldWidhet in self.inputFragments:
                answers.append(inputFieldWidhet.text())

            return answers


    def __init__(self, viewManager, codePart, parent=None):
        super().__init__(parent)
        self.viewManager = viewManager

        self.setStyleSheet(f"background-color: {Constants.CODE_PRIMARY};")

        self.leftLayout = QCodeSection.NumberedWidget(len(codePart)+2, parent)

        self.rightLayout = QVBoxLayout()
        self.rightLayout.setContentsMargins(0, 0, 0, 0)
        self.rightLayout.setSpacing(0)
        codeLayout = QCodeSection.CodeLayout(codePart, parent)
        self.rightLayout.addLayout(codeLayout)

        self.nextButton = QBetterPushButton("Next")
        self.rightLayout.addWidget(self.nextButton, alignment=Qt.AlignRight | Qt.AlignBottom)
        
        self.nextButton.setTextColor(Constants.TEXT_BUTTON_COLOR)
        self.nextButton.setBackgroundColor(Constants.BUTTON_COLOR, Constants.BUTTON_HOVER_COLOR, Constants.BUTTON_PRESSED_COLOR)
        self.nextButton.clicked.connect(lambda: (
            self.updateButton(viewManager.check(codeLayout.getAnswers()))
        ))

        self.mainLayout = QHBoxLayout()
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setSpacing(0)
        self.mainLayout.addWidget(self.leftLayout)

        
        self.mainLayout.addLayout(self.rightLayout)
        self.setLayout(self.mainLayout)
    
    wasOk = False
    def updateButton(self, result):
        if result is True:
            if self.wasOk:
                self.viewManager.switchToNextLevel()
            else:
                self.wasOk = True
                self.nextButton.setText("Congratulations! Click here to move to the next level.")
                self.nextButton.setBackgroundColor(Constants.CORRECT_COLOR, Constants.CORRECT_HOVER_COLOR, Constants.CORRECT_PRESSED_COLOR)
        else:
            self.wasOk = False
            self.nextButton.setText("Wrong, try again.")
            self.nextButton.setBackgroundColor(Constants.WRONG_COLOR, Constants.WRONG_HOVER_COLOR, Constants.WRONG_PRESSED_COLOR)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(Constants.CODE_SECONDARY))
        super().paintEvent(event)
