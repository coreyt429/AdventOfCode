"""
Advent Of Code 2026 day 6

"""

# import system modules
import logging
import argparse
from collections import defaultdict
import math


# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)

TEST_MODE = False


def print_lights(grid):
    """Print the grid of lights in a human-readable format."""
    if not TEST_MODE:
        return
    for idx, row in enumerate(grid):
        print("--".join((str(cell) if cell is not None else "." for cell in row)))
        if idx < len(grid) - 1:
            for _ in range(2):
                for _ in row:
                    print("|  ", end="")
                print()
    return


def diagonal_walk_grid(grid_size):
    """Generate the coordinates of the grid in a diagonal walk order."""
    for total in range(2 * grid_size - 1):
        for row in range(max(0, total - grid_size + 1), min(grid_size, total + 1)):
            col = total - row
            yield row, col


def get_first_light(lights):
    """Get the first light to place on the grid."""
    for light, connections in lights.items():
        if len(connections) == 2:
            return light
    return next(iter(lights))


def map_lights(lights):
    """Map the lights onto a grid based on their connections."""
    logger.debug("Mapping lights: %d", len(lights))
    grid_size = int(math.sqrt(len(lights)))
    logger.debug("Grid size: %dx%d", grid_size, grid_size)
    grid = [[None for _ in range(grid_size)] for _ in range(grid_size)]
    placed = set()
    light = get_first_light(lights)
    grid[0][0] = light
    placed.add(light)
    for row, col in diagonal_walk_grid(grid_size):
        if grid[row][col] is not None:
            continue
        logger.debug("Grid cell is empty at: %d,%d", row, col)
        neighbors = get_neighbors(row, col, grid_size)
        logger.debug("Neighbors for empty cell at %d,%d: %s", row, col, neighbors)
        neighbor_values = [
            grid[nx][ny] for nx, ny in neighbors if grid[nx][ny] is not None
        ]
        if 0 in (row, col) or grid_size - 1 in (row, col):
            for light, connections in lights.items():
                if light in placed:
                    continue
                if len(connections) > 3:
                    continue
                if any(neighbor in connections for neighbor in neighbor_values):
                    grid[row][col] = light
                    placed.add(light)
                    break
        else:
            for light, connections in lights.items():
                if light in placed:
                    continue
                matches = set(neighbor_values).intersection(set(connections))
                if len(matches) >= 2:
                    grid[row][col] = light
                    placed.add(light)
                    break

    print_lights(grid)
    logger.debug("Found light with 2 connections: %s", light)
    return grid


def get_neighbors(x, y, grid_size):
    """Get the valid neighboring cells for a given cell in the grid."""
    nbrs = []
    logger.debug("Getting neighbors for: %d,%d, %d", x, y, grid_size)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nx, ny = x + dx, y + dy
        logger.debug("Checking neighbor: %d,%d", nx, ny)
        if 0 <= nx < grid_size and 0 <= ny < grid_size:
            logger.debug("Neighbor is valid: %d,%d", nx, ny)
            nbrs.append((nx, ny))
    return nbrs


def parse_input(input_value):
    """Parse the input into a structured format."""
    parsed = defaultdict(set)
    for line in input_value:
        logger.debug("Parsing line: %s", line)
        light, connections = line.split("-")
        for connection in connections.split(","):
            parsed[light].add(connection)
            parsed[connection].add(light)
    for k, v in parsed.items():
        parsed[k] = list(v)
    return parsed


def get_light_coordinates(light, light_map):
    """Get the coordinates of a specific light in the light map."""
    for i, row in enumerate(light_map):
        for j, val in enumerate(row):
            if val == light:
                return (i, j)
    return None


def rotate_clockwise(grid):
    """Rotate the grid 90 degrees clockwise."""
    return [list(row) for row in zip(*grid[::-1])]


def rotate_counterclockwise(grid):
    """Rotate the grid 90 degrees counterclockwise."""
    return [list(row) for row in zip(*grid)][::-1]


def flip_horizontal(grid):
    """Flip the grid horizontally (swap left and right)."""
    return [row[::-1] for row in grid]


def flip_vertical(grid):
    """Flip the grid vertically (swap top and bottom)."""
    return [row[:] for row in grid[::-1]]


def orientations(grid):
    """Generate all possible orientations of the grid, including rotations and horizontal flips."""
    current = [row[:] for row in grid]

    for _ in range(4):
        yield current
        yield flip_horizontal(current)
        # yield flip_vertical(current)
        current = rotate_clockwise(current)


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    lights = parse_input(input_value)
    light_map = map_lights(lights)
    middle_index = len(light_map) // 2
    logger.debug("Middle index: %d,%d", middle_index, middle_index)
    if part == 1:
        return light_map[middle_index][middle_index]
    logger.debug("Debugging specific light coordinates: %s", len(light_map))
    target_coords = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
    check_light = "2026"
    if TEST_MODE:
        target_coords = {"1": (11, 20), "3": (10, 22), "2": (12, 20)}
        check_light = "7"
    for test_grid in orientations(light_map):
        coordinates = {
            "1": get_light_coordinates("1", test_grid),
            "2": get_light_coordinates("2", test_grid),
            "3": get_light_coordinates("3", test_grid),
            check_light: get_light_coordinates(str(check_light), test_grid),
        }
        offset = (
            target_coords["1"][0] - coordinates["1"][0],
            target_coords["1"][1] - coordinates["1"][1],
        )
        logger.debug("Coordinates: %s", coordinates)
        for k, v in coordinates.items():
            coordinates[k] = (v[0] + offset[0], v[1] + offset[1])
        logger.debug("Offset: %s", offset)
        logger.debug("Adjusted coordinates: %s", coordinates)
        if (
            coordinates["1"] == target_coords["1"]
            and coordinates["2"] == target_coords["2"]
            and coordinates["3"] == target_coords["3"]
        ):
            logger.debug("Found matching orientation.")
            break
    return coordinates[check_light]


YEAR = 2026
DAY = 6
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
    TEST_MODE = args.test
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
