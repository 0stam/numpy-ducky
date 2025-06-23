import os
import sys
from pathlib import Path

def get_asset_path(relative_path: str|Path) -> str:
    try:
        base_path = sys._MEIPASS  # Check if inside PyInstaller bundle
    except AttributeError:
        base_path = os.path.abspath(".")

    return str(Path(base_path) / "assets" / Path(relative_path))
