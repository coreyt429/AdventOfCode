"""
Advent Of Code 2026 day 1

Fairly easy, my initial solution used sorting and slicing to get the top 3 keys.

Afterward, Codex suggested Counter and nsmallest/most_common is more efficient.

That approach is more efficient for large datasets, but leaving my solution intact

"""

# import system modules
import logging
import argparse
from collections import defaultdict
from math import prod

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    data = defaultdict(int)
    for k in input_value:
        data[int(k)] += 1
    reverse_sort = True
    if part == 2:
        reverse_sort = False
    target_keys = sorted(data.items(), key=lambda x: x[1], reverse=reverse_sort)[:3]
    logger.debug("Top keys: %s", target_keys)
    return prod([k for k, v in target_keys])


# Codex solution, seems twice as fast as mine, need to remember that Counter exists
# from collections import Counter
# from heapq import nsmallest
# from math import prod

# def solve(input_value, part):
#     counts = Counter(map(int, input_value))

#     if part == 2:
#         targets = nsmallest(3, counts, key=counts.get)
#     else:
#         targets = [key for key, _ in counts.most_common(3)]

#     logger.debug("Selected keys: %s", targets)
#     return prod(targets)

YEAR = 2026
DAY = 1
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
