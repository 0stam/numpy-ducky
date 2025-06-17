from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase


class Constants:
    BAKCGORUND_COLOR = "#D7AC00"
    TEXT_COLOR = "#000000"
    
    CODE_PRIMARY = "#999999"
    CODE_SECONDARY = "#E0E0E0"

    CODE_INPUT_BACKGROUND = "#ffffff"
    CODE_INPUT_TEXT = "#000000"

    CODE_INPUT_TEXT_HIGHLIGHT = "#000"
    CODE_INPUT_TEXT_HIGHLIGHT_BACKGROUND = "#D7AC00"

    NEXT_BUTTON_COLOR = "#D11606"
    

    TEXT_FONT_BASE = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont("assets/fonts/Jua-Regular.ttf"))[0]
    CODE_FONT_BASE = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont("assets/fonts/SourceCodePro-Regular.ttf"))[0]
