"""
Advent Of Code 2026 day 3

"""

# import system modules
import logging
import argparse
from itertools import combinations

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error
from grid import Grid  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)


def find_squares_any_orientation(points):
    """Find all squares formed by the given points, considering any orientation."""
    points = set(points)
    squares = set()

    for (x1, y1), (x2, y2) in combinations(points, 2):
        dx = x2 - x1
        dy = y2 - y1

        for rx, ry in [(-dy, dx), (dy, -dx)]:
            p3 = (x1 + rx, y1 + ry)
            p4 = (x2 + rx, y2 + ry)

            if p3 in points and p4 in points:
                squares.add(frozenset([(x1, y1), (x2, y2), p3, p4]))

    return squares


def find_squares(points):
    """Find all upright squares formed by the given points."""
    points = set(points)
    squares = set()

    for (x1, y1), (x2, y2) in combinations(points, 2):
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)

        if dx != dy or dx == 0:
            continue

        if (x1, y2) in points and (x2, y1) in points:
            squares.add(frozenset([(x1, y1), (x2, y2), (x1, y2), (x2, y1)]))

    return squares


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    grid = Grid(input_value)
    trees = set()
    for point in grid:
        if grid[point] == "#":
            trees.add(point)
    logger.debug("Trees: %s", trees)
    if part == 1:
        squares = find_squares(trees)
    else:
        squares = find_squares_any_orientation(trees)
    for square in squares:
        logger.debug("Square: %s", square)
    return len(squares)


YEAR = 2026
DAY = 3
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
