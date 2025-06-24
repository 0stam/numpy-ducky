from PySide6.QtGui import QFontDatabase
from utils.paths import get_asset_path


class Constants:
    BAKCGORUND_COLOR = "#D7AC00"
    VISUALISATION_BACKGROUND_COLOR = "#dbca84"
    TEXT_COLOR = "#FFFFFF"
    
    CODE_PRIMARY = "#999999"
    CODE_SECONDARY = "#E0E0E0"

    CODE_INPUT_BACKGROUND = "#ffffff"
    CODE_INPUT_TEXT = "#000000"

    CODE_INPUT_TEXT_HIGHLIGHT = "#000"
    CODE_INPUT_TEXT_HIGHLIGHT_BACKGROUND = "#D7AC00"

    TEXT_BUTTON_COLOR = "#FFFFFF"

    BUTTON_COLOR = "#2C3E50"
    BUTTON_HOVER_COLOR = "#3E556A"      
    BUTTON_PRESSED_COLOR = "#1A252F"    

    WRONG_COLOR = "#D11606"
    WRONG_HOVER_COLOR = "#FF3B2E"
    WRONG_PRESSED_COLOR = "#9C0D03"

    CORRECT_COLOR = "#2E7D32"
    CORRECT_HOVER_COLOR = "#4CAF50"
    CORRECT_PRESSED_COLOR = "#1B5E20"

    TEXT_FONT_BASE = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(get_asset_path("fonts/Jua-Regular.ttf")))[0]
    CODE_FONT_BASE = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(get_asset_path("fonts/SourceCodePro-Regular.ttf")))[0]
