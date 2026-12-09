"""
Advent Of Code 2026 day 8

"""

# import system modules
import logging
import argparse
from math import isqrt

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)


def get_character(seed, index):
    """Return the character at a zero-based index."""
    if not seed:
        raise ValueError("Seed must not be empty")
    if index < 0:
        raise ValueError("Index must be nonnegative")

    # A one-character seed produces only that character.
    if len(seed) == 1:
        return seed[0]

    while index >= len(seed):
        distance = index - len(seed)

        # Find which appended block contains this index.
        step = (isqrt(8 * distance + 1) + 1) // 2
        block_start = step * (step - 1) // 2
        offset = distance - block_start

        # Block = phrase[step - 1 : 2 * step - 1][::-1]
        index = 2 * step - 2 - offset

    return seed[index]


def solve(input_value, part):
    """Solve the puzzle for the given input and part."""
    seed = input_value[0].split(": ")[1]
    start = int(input_value[1].split(": ")[1])
    length = int(input_value[2].split(": ")[1])

    if part == 2:
        start += 100_000_000_000_000

    return "".join(
        get_character(seed, index) for index in range(start - 1, start - 1 + length)
    )


YEAR = 2026
DAY = 8
input_format = {
    1: "lines",
    2: "lines",
}

funcs = {
    1: solve,
    2: solve,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--submit", action="store_true")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    if args.debug:
        logger.setLevel(logging.DEBUG)
    aoc = AdventOfCode(
        year=YEAR,
        day=DAY,
        input_formats=input_format,
        funcs=funcs,
        test_mode=args.test,
    )
    aoc.run(submit=args.submit)
