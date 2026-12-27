"""Record how real Python and NumPy answer player input.

The browser evaluator is tested against the file this script writes.

    python tools/record_reference.py [--full] [--out PATH]
"""

import argparse
import itertools
import json
import platform
import random
import re
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LEVELS_PATH = ROOT / "assets/levels/levels.json"
DEFAULT_OUT = ROOT / "tests/fixtures/reference.json"

SHAPES = [[5], [4, 7], [2, 2, 3], [4, 5, 3]]
GENERATED_SHAPES = SHAPES[:3]
ALPHABET = "0129[](),:- "

LEVEL_ANSWERS = [
    "2", "7", "11", "-1", "11", "3:5", "1:4", "4:", "4:", ":9", ":", ":-1", "::3", "3::2",
    "[2,3,6,7]", "2,1", "3,6", "1,3", "1:4,1:3", ":2,4:", ":2,1:6:2", "1", ":,1", "3", ":,7",
    ":,3:5", "2:4", "[0,1,3],[0,2,1]", "1,0,1", "1:3,:2,:2", ":,:,0", ":,:,-1", ":,3", "1",
]

HANDWRITTEN = [
    "", "   ", "a", "9", "-9", "1,2", "[1,9]", "[1", "(1", "[1:3", "1:3]", "1)", "(1]", "1-",
    "-", "--1", "5-3", "01", "00", "1 2", "[1 2]", "(1 2)", ",", "1,", "[1,,2]", "::0", "::-1",
    "1:2:3:4", "[1:2]", "(1:2)", "0][1", "0],[1", "0]-[1", "4]-[99", "0]-[", "0](1", "0]:[1",
    "(1)(2)", "[1](2)", "[1][0]", "[1][5]", "[1][0:1]", "(1,2)[0]", "1:(2,)", "[1,2]-1",
    "-[1]", "-(1,2)", "()", "[]", "[[]]", "[[],[1]]", "[()]", "(1,2)", "[(0,1)]", "[0,0]",
    "[[0,1],[1,0]]", "[1,[2,3]]", "[0,1],[0,1,2]", "[0,1],:", ":,[0,1]", "[0,1],:,[0,1]",
    "0,:,[1,2]", "[0,1],0", "[5],0,0", "0,0,0,0",
    "9223372036854775807", "9223372036854775808", "[9223372036854775808]",
    "99999999999999999999", "[99999999999999999999]", "\u0663", "1\u00a0",
    "-9223372036854775809", "18446744073709551616", "[9223372036854775808,-1]",
    "[1][9223372036854775808]", "0]-9223372036854775808-[1", "1]-[9223372036854775807",
    "]", "]0[[", "][][[", "],[-12 0", "0[]", "1 - ]", "1:2 3", "[[],[[]]]", "[[1,2],1]",
    *(bracket * depth for bracket in "([" for depth in (150, 201, 1000)),
    *(a * depth + "0" + b * depth for a, b in ("()", "[]") for depth in (150, 201, 1000)),
]

PIECES = ["0", "1", "2", "-1", "-2", "9", ":", "1:", ":2", "-2:", "::2", "::-1", "0:2", "[0,1]",
          "[1]", "[]", "[-1,0]", "[[0,1],[1,0]]", "[[0],[1]]", "(0,1)", "()", "1-1", "[0,9]"]


def record(dimensions: list[int], code: str) -> list[int] | str:
    """Return the selected flat indexes, or the message shown to the player."""
    if not code:
        return "User code cannot be empty."

    if not re.fullmatch(r"[\d\[\]\(\),:\s-]+", code):
        return ("Invalid input format. You can use only digits, brackets [](), commas, colons, "
                "whitespace, and hyphens.")

    total = int(np.prod(dimensions))
    base_array = np.arange(total).reshape(dimensions)

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            selected = eval(f"base_array[{code}]", {"__builtins__": None, "np": np},
                            {"base_array": base_array})
            mask = np.zeros(total, dtype=int)
            mask[selected.flatten()] = 1
    except Exception as e:
        return f"Error evaluating expression: {e}"

    return np.flatnonzero(mask).tolist()


def random_code(rng: random.Random) -> str:
    if rng.random() < 0.5:
        return "".join(rng.choices(ALPHABET, k=rng.randint(4, 14)))

    code = ",".join(rng.choices(PIECES, k=rng.randint(1, 3)))
    if rng.random() < 0.3:
        code = code.replace(",", "][", 1)
    if rng.random() < 0.6:
        position = rng.randint(0, len(code))
        code = code[:position] + rng.choice([*ALPHABET, ""]) + code[position + rng.randint(0, 1):]
    return code or "0"


def build(full: bool) -> dict:
    errors: dict[str, int] = {}

    def group(name: str, dimensions: list[int], codes: list[str]) -> dict:
        cases = []
        for code in dict.fromkeys(codes):
            result = record(dimensions, code)
            if isinstance(result, str):
                result = errors.setdefault(result, len(errors))
            cases.append([code, result])
        return {"name": name, "dimensions": dimensions, "cases": cases}

    levels = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
    groups = [
        group(f"level {i}", level["dimensions"], [answer])
        for i, (level, answer) in enumerate(zip(levels, LEVEL_ANSWERS, strict=True))
    ]
    groups += [group("handwritten", shape, HANDWRITTEN) for shape in SHAPES]

    short = ["".join(chars) for length in range(1, 6 if full else 4)
             for chars in itertools.product(ALPHABET, repeat=length)]
    rng = random.Random(0)
    for shape in GENERATED_SHAPES:
        groups.append(group("exhaustive", shape, short))
        groups.append(group("random", shape,
                            [random_code(rng) for _ in range(50_000 if full else 2_000)]))

    return {"python": platform.python_version(), "numpy": np.__version__,
            "errors": list(errors), "groups": groups}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--full", action="store_true", help="record a much larger set")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    text = json.dumps(build(args.full), separators=(",", ":"))
    args.out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
