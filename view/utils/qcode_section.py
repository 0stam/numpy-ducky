from typing import Sequence
from view.utils.qresponsive_label import QResponsiveLabel
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QBoxLayout
from view.utils.qinline_edit import QInlineEdit
from PySide6.QtGui import QPainter, QColor, QKeyEvent, QPaintEvent
from PySide6.QtCore import Qt, Signal
from constants import Constants
from view.utils.qresponsive_push_button import QResponsivePushButton

class Fragment(QWidget):
    def get_widget(self) -> QWidget:
        raise NotImplementedError("This method should be overridden by subclasses.")

class TextFragment(Fragment):
    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.label = QResponsiveLabel(text, 12, Constants.CODE_FONT_BASE)
        self.label.set_text_color(Constants.CODE_PRIMARY)
        self.label.set_background_color(Constants.CODE_SECONDARY)

    def get_widget(self) -> QResponsiveLabel:
        return self.label

class InputFragment(Fragment):
    def __init__(self, length: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.input = QInlineEdit(length, parent=parent)

        self.input.set_highlighted_colors(Constants.CODE_INPUT_TEXT_HIGHLIGHT_BACKGROUND, Constants.CODE_INPUT_TEXT_HIGHLIGHT)

        style = self.input.styleSheet()
        self.input.setStyleSheet(style + "background-color: #ffffff; color:#000;")

    def get_widget(self) -> QInlineEdit:
        return self.input



class QCodeSection(QWidget):
    code_submitted = Signal(list)
    next_clicked = Signal()

    class NumberedWidget(QWidget):
        def __init__(self, how_many: int, parent: QWidget | None = None) -> None:
            super().__init__(parent)

            self.how_many = how_many
            self.setStyleSheet(f"background-color: {Constants.CODE_PRIMARY};") 

            self.setLayout(QVBoxLayout(self))
            self.layout().setSpacing(0)
            self.layout().setContentsMargins(5, 5, 5, 5)

            self.labels = []
            for i in range(how_many):
                label = QResponsiveLabel(str(i + 1), 12)
                label.setStyleSheet(f"color: {Constants.CODE_SECONDARY};")
                self.labels.append(label)
                self.layout().addWidget(label, alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        
        def paintEvent(self, event: QPaintEvent) -> None:
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor(Constants.CODE_PRIMARY))
            super().paintEvent(event)

    class CodeLayout(QVBoxLayout):
        def __init__(self, fragmented_text: Sequence[Sequence[Fragment]]=[[]], parent: QWidget | None = None) -> None:
            super().__init__(parent)
            self.setSpacing(0)
            self.setContentsMargins(5,2,5,0)
            self.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignLeft)
            self.update_fragments(fragmented_text)


        def update_fragments(self, fragmented_text: Sequence[Sequence[Fragment]]) -> None:
            self.inputFragments = []

            for line in fragmented_text:
                layout = QHBoxLayout()
                layout.setAlignment(Qt.AlignLeft)
                
                for fragment in line:
                    layout.addWidget(fragment.get_widget())
                    if isinstance(fragment, InputFragment):
                        self.inputFragments.append(fragment.get_widget()) #order is important, that's why we don't look for input fields in children
                layout.addStretch()
                
                self.addLayout(layout)
            

        def get_answers(self) -> list[str]:
            answers = []
            for input_field_widht in self.inputFragments:
                answers.append(input_field_widht.text())

            return answers


    def __init__(self, code_part: Sequence[Sequence[Fragment]], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setStyleSheet(f"background-color: {Constants.CODE_PRIMARY};")

        self.left_layout = QCodeSection.NumberedWidget(len(code_part)+2, parent)

        self.right_layout = QVBoxLayout()
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(0)

        self.code_layout = QCodeSection.CodeLayout(code_part, parent)
        self.right_layout.addLayout(self.code_layout)

        self.next_button = QResponsivePushButton("Check")
        self.reset_next_button()
        self.right_layout.addWidget(self.next_button, alignment=Qt.AlignRight | Qt.AlignBottom)
        self.next_button.clicked.connect(self._on_next_button_clicked)

        self.main_layout = QHBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        self.main_layout.addWidget(self.left_layout)

        self.main_layout.addLayout(self.right_layout)
        self.setLayout(self.main_layout)

    def _on_next_button_clicked(self) -> None:
        if not self.was_ok:
            self.code_submitted.emit(self.code_layout.get_answers())
        else:
            self.next_clicked.emit()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.next_button.animateClick()
        else:
            super().keyPressEvent(event)

    def reset_next_button(self) -> None:
        self.was_ok = False
        self.next_button.setText("Check")
        self.next_button.set_text_color(Constants.TEXT_BUTTON_COLOR)
        self.next_button.set_background_color(Constants.BUTTON_COLOR, Constants.BUTTON_HOVER_COLOR, Constants.BUTTON_PRESSED_COLOR)

    def update_button(self, result: bool) -> None:
        if result:
            if not self.was_ok:
                self.was_ok = True
                self.next_button.setText("Correct! Next level")
                self.next_button.set_background_color(Constants.CORRECT_COLOR, Constants.CORRECT_HOVER_COLOR, Constants.CORRECT_PRESSED_COLOR)
        else:
            self.was_ok = False
            self.next_button.setText("Wrong, try again.")
            self.next_button.set_background_color(Constants.WRONG_COLOR, Constants.WRONG_HOVER_COLOR, Constants.WRONG_PRESSED_COLOR)

    def update_fragments(self, fragmented_text: Sequence[Sequence[Fragment]]) -> None:
        new_code_layout = QCodeSection.CodeLayout(fragmented_text)
        replace_child_layout(self.right_layout, self.code_layout, new_code_layout)
        self.code_layout = new_code_layout
        self.reset_next_button()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(Constants.CODE_SECONDARY))
        super().paintEvent(event)

def delete_layout(layout: QBoxLayout) -> None:
    if layout is None:
        return

    while layout.count():
        item = layout.takeAt(0)

        child_widget = item.widget()
        if child_widget:
            child_widget.setParent(None)
            child_widget.deleteLater()

        child_layout = item.layout()
        if child_layout:
            delete_layout(child_layout)

    layout.deleteLater()

def replace_child_layout(parent_layout: QBoxLayout, old_layout: QBoxLayout, new_layout: QBoxLayout, insert_index: int | None = None) -> None:
    for i in range(parent_layout.count()):
        item = parent_layout.itemAt(i)
        if item.layout() == old_layout:
            parent_layout.takeAt(i)
            delete_layout(old_layout)
            if insert_index is None:
                insert_index = i
            parent_layout.insertLayout(insert_index, new_layout)
            return

    raise ValueError("Old layout not found in parent layout.")
