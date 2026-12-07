"""
Advent Of Code 2026 day 7

"""

# import system modules
import logging
import argparse
from collections import defaultdict
import re
import sympy as sp

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)

YEAR = 2026
DAY = 7


def solve_coordinates(equations, target):
    """Solve for the coordinates of the target given a list of linear equations.

    Args:
        equations (list): A list of tuples, each containing a dictionary of coefficients
          and a result tuple.
        target (str): The name of the target variable to solve for.

    Returns:
        tuple: The coordinates of the target variable as a tuple (x, y).
    """
    names = sorted({name for coefficients, _ in equations for name in coefficients})
    symbols = [sp.Symbol(name) for name in names]
    variables = dict(zip(names, symbols))

    # Same coefficients for x and y; different right-hand sides.
    matrix = sp.Matrix(
        [[coefficients.get(name, 0) for name in names] for coefficients, _ in equations]
    )
    rhs = sp.Matrix([point for _, point in equations])

    solutions = []
    for axis in range(2):
        result = sp.linsolve((matrix, rhs[:, axis]), symbols)

        if result == sp.EmptySet:
            raise ValueError("The input contains conflicting equations")

        solutions.append(dict(zip(symbols, next(iter(result)))))

    target_symbol = variables[target]
    return tuple(solution[target_symbol] for solution in solutions)


def parse_line(line, line_number):
    """Parse a single line into terms and result.

    Args:
        line (str): The input line to parse.
        line_number (int): The line number for error reporting.

    Returns:
        tuple: A tuple containing the list of terms and the result tuple.
    """
    if match := re.fullmatch(r"(\w+) is at ([+-]?\d+),([+-]?\d+)", line):
        name, x, y = match.groups()
        terms = [(name, 1)]
        result = (int(x), int(y))

    elif match := re.fullmatch(r"(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)", line):
        name, dx, dy, other = match.groups()
        terms = [(name, 1), (other, -1)]
        result = (int(dx), int(dy))

    elif match := re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line):
        middle, left, right = match.groups()
        terms = [(middle, 2), (left, -1), (right, -1)]
        result = (0, 0)

    else:
        raise ValueError(f"Invalid input at line {line_number}: {line!r}")
    return terms, result


def parse_input(lines):
    """Parse the input lines into a list of equations."""
    equations = []

    for line_number, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue

        terms, result = parse_line(line, line_number)

        # Combine coefficients if a name occurs twice in one equation.
        coefficients = defaultdict(int)
        for name, coefficient in terms:
            coefficients[name] += coefficient

        equations.append(
            (
                {name: c for name, c in coefficients.items() if c},
                result,
            )
        )

    return equations


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    target = "SHOVEL"
    if part == 2:
        target = "X"
    logger.debug("Solving for part %s, target: %s", part, target)
    equations = parse_input(input_value)
    logger.debug("equations: %s", equations)
    coordinates = solve_coordinates(equations, target)
    logger.debug("Coordinates for target: %s", coordinates)
    return coordinates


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
