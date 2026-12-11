"""
Advent Of Code 2026 day 10

"""

# import system modules
from collections import deque
from heapq import heappop, heappush
import logging
import argparse
from math import prod

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error
from grid import Grid  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)


def load_blocks(lines):
    """Load blocks of lines separated by empty lines."""
    blocks = []
    current_block = []
    for line in lines:
        if line.strip() == "":
            if current_block:
                blocks.append(current_block)
                current_block = []
        else:
            current_block.append(line)
    if current_block:
        blocks.append(current_block)
    return blocks


def find_bots(grid):
    """Find all bots in the grid."""
    bots = []
    for point in grid:
        if grid.get_point(point) == "@":
            bots.append(point)
    return bots


def find_shelters(grid):
    """Find all shelters in the grid."""
    shelters = []
    for point in grid:
        if grid.get_point(point) == "S":
            shelters.append(point)
    return shelters


def shortest_path(start, targets, grid):
    """Find the shortest path from start to any of the target points in the grid."""
    queue = deque([(start, 0)])
    visited = set()
    while queue:
        point, dist = queue.popleft()
        logger.debug(
            "Visiting point %s (%s) with distance %d",
            point,
            grid.get_point(point),
            dist,
        )
        if point in visited:
            continue

        visited.add(point)
        if point in targets:
            return dist
        for _, neighbor in grid.get_neighbors(
            point, directions=["n", "s", "e", "w"]
        ).items():
            logger.debug(
                "Checking neighbor %s (%s)", neighbor, grid.get_point(neighbor)
            )
            if grid.get_point(neighbor) == "#":
                logger.debug("Neighbor %s is a wall, skipping", neighbor)
                continue
            if neighbor not in visited:
                queue.append((neighbor, dist + 1))
    return float("inf")


def pairwise_shelter_distances(bots, targets, movements):
    """Reverse BFS for each bot pair under shared broadcast commands."""
    regions = []
    for bot in bots:
        region = {bot}
        pending = [bot]
        while pending:
            point = pending.pop()
            for movement in movements.values():
                neighbor = movement[point]
                if neighbor not in region:
                    region.add(neighbor)
                    pending.append(neighbor)
        regions.append(region)

    predecessors = {
        direction: {point: [] for point in movement}
        for direction, movement in movements.items()
    }
    for direction, movement in movements.items():
        for point, destination in movement.items():
            predecessors[direction][destination].append(point)

    tables = []
    # A self-pair also supplies an individual distance for the one-bot case.
    pairs = [(i, j) for i in range(len(bots)) for j in range(i + 1, len(bots))]
    if len(bots) == 1:
        pairs = [(0, 0)]
    for first, second in pairs:
        goals = [
            (left, right)
            for left in regions[first] & targets
            for right in regions[second] & targets
        ]
        distances = {goal: 0 for goal in goals}
        queue = deque(goals)
        while queue:
            left, right = queue.popleft()
            distance = distances[left, right] + 1
            for reverse in predecessors.values():
                for previous_left in reverse[left]:
                    if previous_left not in regions[first]:
                        continue
                    for previous_right in reverse[right]:
                        if previous_right not in regions[second]:
                            continue
                        previous = (previous_left, previous_right)
                        if previous not in distances:
                            distances[previous] = distance
                            queue.append(previous)
        tables.append((first, second, distances))
    return tables


def broadcast_shelter_bots(bots, targets, grid):
    """Find a shortest broadcast sequence with pairwise-guided A*."""
    directions = ("n", "s", "e", "w")
    # The Grid neighbor cache is shared across differently sized input blocks.
    grid.clear_neighbor_cache()
    walkable = {point for point in grid if grid.get_point(point) != "#"}
    movements = {direction: {} for direction in directions}
    for point in walkable:
        neighbors = grid.get_neighbors(point, directions=directions)
        for direction in directions:
            neighbor = neighbors.get(direction)
            movements[direction][point] = neighbor if neighbor in walkable else point

    targets = set(targets)
    initial_state = tuple(bots)
    tables = pairwise_shelter_distances(bots, targets, movements)
    infinity = float("inf")

    def remaining_distance(state):
        # Every full solution must solve each pair; their maximum is admissible.
        return max(
            (
                distances.get((state[first], state[second]), infinity)
                for first, second, distances in tables
            ),
            default=0,
        )

    estimate = remaining_distance(initial_state)
    if estimate == infinity:
        return infinity
    # Break equal f scores in favor of deeper states, without changing optimality.
    heap = [(estimate, 0, initial_state)]
    best = {initial_state: 0}
    count = 0
    while heap:
        _, negative_distance, bots_state = heappop(heap)
        distance = -negative_distance
        if distance != best[bots_state]:
            continue
        count += 1
        if count % 1000 == 0:
            logger.debug("Iteration %d, heap size %d", count, len(heap))
        if all(bot in targets for bot in bots_state):
            logger.info(
                "Broadcast solved in %d moves after %d expansions", distance, count
            )
            return distance
        for movement in movements.values():
            state = tuple(movement[bot] for bot in bots_state)
            next_distance = distance + 1
            if next_distance >= best.get(state, infinity):
                continue
            estimate = remaining_distance(state)
            if estimate == infinity:
                continue
            best[state] = next_distance
            heappush(heap, (next_distance + estimate, -next_distance, state))
    return infinity


def shelter_bots(block, broadcast=False):
    """Process a block of input and return the result for shelter bots."""
    grid = Grid(block, use_overrides=False)
    bots = find_bots(grid)
    shelters = find_shelters(grid)
    moves = 0
    if broadcast:
        return broadcast_shelter_bots(bots, shelters, grid)

    for bot in bots:
        current = shortest_path(bot, shelters, grid)
        moves += current
        logger.debug("Bot at %s moves %d steps to shelter", bot, current)
    return moves


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    broadcast = False
    if part == 2:
        broadcast = True
    values = []
    blocks = load_blocks(input_value)
    for block in blocks:
        values.append(shelter_bots(block, broadcast=broadcast))
        logger.info("Result for block: %s", values[-1])
    return prod(values)


YEAR = 2026
DAY = 10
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
