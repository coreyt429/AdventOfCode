"""
Advent Of Code 2026 day 4

"""

# import system modules
import logging
import argparse
import re
from heapq import heappush, heappop


# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)


def find_possible_patterns(line):
    """
    Find all possible patterns for the given line, considering '?' as a wildcard.
    """
    letters = set(line.replace("?", ""))
    potential_patterns = set()
    for pattern_length in range(1, len(line) + 1):
        logger.debug("Checking pattern length %d for line %s", pattern_length, line)
        position = pattern_length - 1
        pattern = line[:pattern_length]
        valid = True
        while position < len(line):
            next_pattern = line[position + 1 : position + pattern_length]
            logger.debug("pattern: %s, next_pattern: %s", pattern, next_pattern)
            for i, char in enumerate(next_pattern):
                if not char in letters:
                    logger.debug("Character %s not in letters for line %s", char, line)
                    continue
                if not pattern[i] in letters:
                    logger.debug(
                        "Character %s at %d not in pattern for line %s, updating pattern",
                        char,
                        i,
                        line,
                    )
                    pattern = pattern[:i] + char + pattern[i + 1 :]
                    continue
                if pattern[i] != char:
                    logger.debug(
                        "Character %s at %d does not match pattern for line %s",
                        char,
                        i,
                        line,
                    )
                    valid = False
                    break
                logger.debug(
                    "how did we git here: pattern %s, next_pattern %s, line %s",
                    pattern,
                    next_pattern,
                    line,
                )
            position += pattern_length
        if valid:
            potential_patterns.add(pattern)
    logger.debug("Potential patterns for line %s: %s", line, potential_patterns)
    return potential_patterns


def find_shortest_match(line):
    """
    Find the shortest match for the given line, considering '?' as a wildcard.
    """

    max_length = len(line)
    target_pattern = re.compile(line.replace("?", "."))
    letters = set(line.replace("?", ""))
    if not letters:
        logger.debug("No letters found for line %s", line)
        letters = set("roygbv")
    logger.debug("Line: %s, Pattern: %s, Letters: %s", line, target_pattern, letters)
    # Implement the logic to find the shortest match here
    heap = []
    potential_patterns = find_possible_patterns(line)
    for pattern in potential_patterns:
        heappush(heap, (len(pattern), pattern))
    seen = set()
    while heap:
        if len(heap) > 1000000000:
            logger.debug(
                "Heap too large, breaking out line %s, heap size %d", line, len(heap)
            )
            break
        length, candidate = heappop(heap)
        if "?" in candidate:
            logger.debug("Candidate contains wildcard '?': %s", candidate)
            question_mark_index = candidate.find("?")
            for char in letters:
                heappush(
                    heap,
                    (
                        length,
                        candidate[:question_mark_index]
                        + char
                        + candidate[question_mark_index + 1 :],
                    ),
                )
            continue
        logger.debug("Popped candidate from heap: %s", candidate)
        if candidate in seen:
            continue
        seen.add(candidate)
        if length > max_length:
            logger.debug("Candidate too long for line %s: %s", line, candidate)
            continue
        if length > 0:
            test_candidate = candidate
            while len(test_candidate) < max_length:
                test_candidate += candidate
            test_candidate = test_candidate[:max_length]
            if target_pattern.fullmatch(test_candidate) and len(test_candidate) > 0:
                logger.debug("Found match for line %s: %s", line, candidate)
                return candidate
    logger.debug("No match found for line %s", line)
    return None


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    result = 0
    if part == 2:
        line = "".join(input_value)
        shortest_match = find_shortest_match(line)
        logger.debug(
            "Shortest match for combined line: %s (%d)",
            shortest_match,
            len(shortest_match) if shortest_match else 0,
        )
        return len(shortest_match) if shortest_match else 0
    for line in input_value:
        shortest_match = find_shortest_match(line)
        logger.debug(
            "Shortest match for line %s: %s (%d)",
            line,
            shortest_match,
            len(shortest_match) if shortest_match else 0,
        )
        if shortest_match:
            result += len(shortest_match)
        else:
            logger.warning("No shortest match found for line %s", line)
            logger.setLevel(logging.DEBUG)
            shortest_match = find_shortest_match(line)
            logger.setLevel(logging.INFO)
    # 7140 too low
    return result


YEAR = 2026
DAY = 4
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
