"""
Advent Of Code 2026 day 2

"""

# import system modules
import logging
import argparse
from collections import defaultdict, Counter
import json

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)

MAP_SEGMENT = "roygbv"


def map_distances():
    """Map distances between colors in the MAP_SEGMENT."""
    distances = defaultdict(dict)
    for i, color in enumerate(MAP_SEGMENT):
        for j, other_color in enumerate(MAP_SEGMENT):
            if i == j:
                distances[color][other_color] = len(MAP_SEGMENT)
            else:
                distances[color][other_color] = ((j - i) + len(MAP_SEGMENT)) % len(
                    MAP_SEGMENT
                )
            logger.debug(
                "Distance from %s-%s to %s-%s: %s",
                i,
                color,
                j,
                other_color,
                distances[color][other_color],
            )

    return distances


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    distances = map_distances()
    logger.debug("Distances: %s", json.dumps(distances))
    if part == 1:
        for line in input_value:
            logger.debug("Processing line: %s", line)
            moves = 0
            current_position = "r"
            for move in line:
                logger.debug(
                    "Current Position: %s, Next Move: %s, spaces: %s",
                    current_position,
                    move,
                    distances[current_position][move],
                )
                moves += distances[current_position][move]
                current_position = move
                logger.debug(
                    "Move: %s, Current Position: %s, Moves: %s",
                    move,
                    current_position,
                    moves,
                )
            logger.debug("Total moves for line '%s': %s", line, moves)
        return moves
    for line in input_value:
        program = Counter(line)
        logger.debug("Program Counter for line '%s': %s", line, program)
        current_position = "r"
        distance_traveled = 0
        while program:
            current_distances = distances[current_position]
            next_move = max(program, key=current_distances.__getitem__)
            moves = current_distances[next_move]
            distance_traveled += moves
            current_position = next_move
            program[next_move] -= 1
            if program[next_move] == 0:
                del program[next_move]
            logger.debug(
                "Next Move: %s, Current Position: %s, Moves: %s",
                next_move,
                current_position,
                moves,
            )
        logger.debug("Total moves for line '%s': %s", line, distance_traveled)
    return distance_traveled


YEAR = 2026
DAY = 2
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
