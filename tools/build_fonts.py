"""Make the small web fonts from the full ones in assets/fonts.

Only keeps the characters the game needs. Run it after adding new characters to the levels.
Needs `pip install fonttools brotli`.

    python tools/build_fonts.py
"""

import json
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets/fonts"
OUT = ROOT / "src/assets/fonts"

FONTS = {
    "Jua-Regular.ttf": ("jua.woff2", None),
    # "Source" is a reserved name, so a changed version has to be called something else
    "SourceCodePro-Regular.ttf": ("ducky-code.woff2", "Ducky Code"),
}


def game_characters() -> str:
    levels = json.loads((ROOT / "assets/levels/levels.json").read_text(encoding="utf-8"))
    characters = {chr(code) for code in range(0x20, 0x7F)}
    for level in levels:
        characters.update(level["description"])
    return "".join(sorted(characters))


def rename(font: TTFont, name: str) -> None:
    names = {1: name, 3: f"{name} Regular", 4: f"{name} Regular", 6: name.replace(" ", "") + "-Regular"}
    for record in list(font["name"].names):
        if record.nameID in names:
            record.string = names[record.nameID]
        elif record.nameID in (16, 17, 25):
            font["name"].removeNames(nameID=record.nameID)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    characters = game_characters()

    for source, (target, new_name) in FONTS.items():
        font = TTFont(SOURCE / source)
        missing = [c for c in characters if ord(c) not in font.getBestCmap()]
        if missing:
            print(f"{source} has no {missing}, browsers will show these in another font")

        options = subset.Options(flavor="woff2", name_IDs=["*"])
        subsetter = subset.Subsetter(options)
        subsetter.populate(text=characters)
        subsetter.subset(font)
        if new_name:
            rename(font, new_name)
        font.flavor = "woff2"
        font.save(OUT / target)

    (OUT / "characters.txt").write_text(characters, encoding="utf-8")


if __name__ == "__main__":
    main()
