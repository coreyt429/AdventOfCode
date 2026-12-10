"""
Advent Of Code 2026 day 9

"""

# import system modules
import logging
import argparse

import sys
import traceback

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error
from grid import Grid  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)

trace_map = {
    "F": {
        "n": set((None, "L", "-", "J", "#")),
        # 's': set(('|','J', 'L')),
        # 'e': set(('7','-','J')),
        "w": set((None, "J", "7", "|", "#")),
    },
    "7": {
        "n": set((None, "-", "J", "L", "#")),
        # 's': set(('|','L', 'J')),
        "e": set((None, "|", "L", "F", "#")),
        # 'w': set(('F','-', 'L')),
    },
    "|": {
        "n": set(("F", "7", "|")),
        "s": set(("J", "L", "|")),
        # 'e': set(('F','L','|','#')),
        # 'w': set(('J','7','|','#')),
    },
    "-": {
        # 'n': set(('J','L','-','#')),
        # 's': set(('F','7','-','#')),
        "w": set(("F", "L", "-")),
        "e": set(("J", "7", "-")),
    },
    "L": {
        # 'n': set(('|','7', 'F')),
        "s": set(("7", "F", "-", "#", None)),
        # 'e': set(('J','7','-')),
        "w": set(("J", "7", "|", "#", None)),
    },
    "J": {
        # 'n': set(('|','7', 'F')),
        "s": set(("7", "F", "-", "#", None)),
        # 'w': set(('L','F','-')),
        "e": set(("L", "F", "|", "#", None)),
    },
}

trace_connections = {
    "n": set(("|", "7", "F", ".")),
    "s": set(("|", "J", "L", ".")),
    "e": set(("7", "J", "-", ".")),
    "w": set(("F", "L", "-", ".")),
}

trace_types = {
    "F": set(("s", "e")),
    "7": set(("s", "w")),
    "|": set(("n", "s")),
    "-": set(("e", "w")),
    "L": set(("n", "e")),
    "J": set(("n", "w")),
    # '#': set(),
    # '.': set(('n','s','e','w')),
}

print_times = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def potential_connections(point, grid):
    """Get potential connections for a point in the grid"""
    neighbors = grid.get_neighbors(point, directions=["n", "s", "w", "e"])
    connections = set()
    for direction, neighbor in neighbors.items():
        if neighbor is None:
            continue
        neighbor_value = grid.get_point(neighbor)
        logger.debug(
            (
                "Checking potential connections for point %s with ",
                "neighbor value %s in direction %s, trace connections %s",
            ),
            point,
            neighbor_value,
            direction,
            trace_connections[direction],
        )
        if neighbor_value in trace_connections.get(direction, ()):
            connections.add(direction)
    return connections


def evaluate_traces(grid):
    """Identify and place traces in the grid based on neighbor requirements."""
    print_time = 0
    for point in grid:
        trace = grid.get_point(point)
        if trace in print_times:
            print_factor = 1 + (point[1]) + (point[0] * 1000)
            logger.debug(
                "Evaluating trace %s at point %s with print factor %s and print time %s",
                trace,
                point,
                print_factor,
                print_times[trace],
            )
            print_time += print_times[trace] * print_factor
    return print_time


def set_point(grid, point, trace_type):
    """Set a point in the grid with the given trace type"""
    logger.debug(
        "Setting point %s to trace type %s, called from %s",
        point,
        trace_type,
        traceback.format_stack(),
    )
    grid.set_point(point, trace_type)


def get_forced_connections(point, grid):
    """Get forced connections for a point in the grid"""
    neighbors = grid.get_neighbors(point, directions=["n", "s", "w", "e"])
    logger.debug(
        "Checking forced connections for point %s with neighbors %s",
        point,
        neighbors,
    )
    forced_connections = set()
    for direction, neighbor in neighbors.items():
        if neighbor is None:
            continue
        neighbor_value = grid.get_point(neighbor)
        logger.debug(
            "Direction %s Neighbor %s has value %s",
            direction,
            neighbor,
            neighbor_value,
        )
        if neighbor_value in trace_map:
            if direction in trace_map[neighbor_value]:
                forced_connections.add(direction)
        if len(forced_connections) > 2:
            logger.warning(
                "Forced connections exceed 2 for point %s: %s",
                point,
                forced_connections,
            )
            sys.exit(1)
    return forced_connections


def set_forced_connection(point, grid, forced_connections):
    """Set a point in the grid based on forced connections"""
    for trace_type, trace_conns in trace_types.items():
        logger.debug(
            (
                "Checking trace type %s with connections %s ",
                "against forced connections %s",
            ),
            trace_type,
            trace_conns,
            forced_connections,
        )
        if trace_conns == forced_connections:
            logger.debug("Forced connections match trace type %s", trace_type)
            set_point(grid, point, trace_type)
            return True
    return False


def check_trace_types(point, grid):
    """Check possible trace types for a point in the grid"""
    neighbors = grid.get_neighbors(point, directions=["n", "s", "w", "e"])
    for k, v in trace_map.items():
        logger.debug(
            "Evaluating trace type %s with neighbor requirements %s for point %s",
            k,
            v,
            point,
        )
        match_count = 0
        for direction, values in v.items():
            neighbor = neighbors.get(direction)
            if neighbor is None:
                if None in values:
                    logger.debug(
                        "Neighbor in direction %s is None and None is in values %s",
                        direction,
                        values,
                    )
                    match_count += 1
                continue
            neighbor_value = grid.get_point(neighbors[direction])
            logger.debug("Neighbor value obtained, checking point %s", point)
            logger.debug(
                "Neighbor in direction %s has value %s",
                direction,
                neighbor_value,
            )
            if neighbor_value in values:
                logger.debug(
                    "Neighbor %s in direction %s matches values %s",
                    neighbor_value,
                    direction,
                    values,
                )
                match_count += 1
        if match_count == 2:
            logger.debug("Match count is 2 for point %s with trace type %s", point, k)
            set_point(grid, point, k)
            return True
    return False


def identify_traces(grid):
    """
    Identify traces in the grid by matching neighbors with trace_map.

    This method works for the example, but in the larger input, we run
    into things like this:
    ..L
    .|.
    L..

    Where there must by a | above L, so we need to account for possible connections.
    In this case, s is a definite connection, e and west are not possible connections,
    so we must infer that n has to be a connection and place a | there.

    potential connections resolved that issue, but still:
    ||L
    ||F
    L..
    1,139 is ., but has w:L and n:| which both must connect to it, so it must be J

    (5, 1) and (6, 1) are impossible connections |- need to evaluate how that happened
    Fixed a typo in the trace_map for the 'e' direction to include '|' instead of '-'

    """
    flags = {"keep_going": True, "point_set": False}
    while flags["keep_going"]:
        flags["keep_going"] = False
        for point in grid:
            if grid.get_point(point) != ".":
                continue
            if check_trace_types(point, grid):
                flags["keep_going"] = True
                continue
            potential = potential_connections(point, grid)
            logger.debug("Point %s has potential connections: %s", point, potential)
            if len(potential) == 2:
                flags["point_set"] = False
                for trace_type, trace_conns in trace_types.items():
                    logger.debug(
                        (
                            "Checking point %s trace type %s with ",
                            "connections %s against potential %s",
                        ),
                        point,
                        trace_type,
                        trace_conns,
                        potential,
                    )
                    if trace_conns == potential:
                        set_point(grid, point, trace_type)
                        flags["point_set"] = True
                        flags["keep_going"] = True
                        break
                if flags["point_set"]:
                    continue

            forced_connections = get_forced_connections(point, grid)
            logger.debug(
                "Forced connections for point %s: %s", point, forced_connections
            )

            if len(forced_connections) == 2:
                if set_forced_connection(point, grid, forced_connections):
                    flags["keep_going"] = True
                    continue


def connections_are_valid(point, trace_type, grid):
    """Check all four edges against fixed neighbors, walls, and boundaries."""
    opposite = {"n": "s", "s": "n", "e": "w", "w": "e"}
    connections = trace_types[trace_type]
    neighbors = grid.get_neighbors(point, directions=list(opposite))
    for direction, reverse in opposite.items():
        neighbor = neighbors.get(direction)
        value = grid.get_point(neighbor) if neighbor is not None else None
        if value == ".":
            continue
        connects = direction in connections
        neighbor_connects = reverse in trace_types.get(value, ())
        if connects != neighbor_connects:
            return False
    return True


def follow_trace(grid):
    """Find one loop with iterative DFS and propagation of candidate domains."""
    opposite = {"n": "s", "s": "n", "e": "w", "w": "e"}
    # Grid caches bounded neighbors globally, including across grid sizes.
    grid.clear_neighbor_cache()
    all_types = frozenset(trace_types)
    points = [point for point in grid if grid.get_point(point) != "#"]
    if not points:
        raise ValueError("The grid contains no traces")
    neighbors = {
        point: grid.get_neighbors(point, directions=list(opposite)) for point in points
    }
    domains = {}
    for point in points:
        value = grid.get_point(point)
        candidates = all_types if value == "." else frozenset((value,))
        domains[point] = frozenset(
            trace for trace in candidates if connections_are_valid(point, trace, grid)
        )

    # Keep only changes on the trail; decision frames do not copy whole grids.
    trail = []

    def restrict(point, candidates):
        if candidates != domains[point]:
            trail.append((point, domains[point]))
            domains[point] = candidates
            return True
        return False

    def propagate(changed_points):
        pending = list(changed_points)
        queued = set(pending)
        while pending:
            point = pending.pop()
            queued.discard(point)
            candidates = domains[point]
            for direction, reverse in opposite.items():
                neighbor = neighbors[point].get(direction)
                if neighbor not in domains:
                    candidates = frozenset(
                        trace
                        for trace in candidates
                        if direction not in trace_types[trace]
                    )
                else:
                    supported = {
                        reverse in trace_types[trace] for trace in domains[neighbor]
                    }
                    candidates = frozenset(
                        trace
                        for trace in candidates
                        if (direction in trace_types[trace]) in supported  # pylint: disable=superfluous-parens
                    )
            if not candidates:
                return False
            if restrict(point, candidates):
                for neighbor in neighbors[point].values():
                    if neighbor in domains and neighbor not in queued:
                        pending.append(neighbor)
                        queued.add(neighbor)
        return True

    def has_premature_loop():
        # A component of fixed traces with both ends connected is sealed off.
        fixed = {
            point: next(iter(candidates))
            for point, candidates in domains.items()
            if len(candidates) == 1
        }
        seen = set()
        for start in fixed:
            if start in seen:
                continue
            pending = [start]
            component = set()
            closed = True
            while pending:
                point = pending.pop()
                if point in component:
                    continue
                component.add(point)
                for direction in trace_types[fixed[point]]:
                    neighbor = neighbors[point].get(direction)
                    if neighbor not in fixed:
                        closed = False
                    elif neighbor not in component:
                        pending.append(neighbor)
            seen.update(component)
            if closed and len(component) < len(points):
                return True
        return False

    def viable(changed_points):
        return propagate(changed_points) and not has_premature_loop()

    if not viable(points):
        raise ValueError("Trace constraints cannot form one loop")
    trail.clear()
    decisions = []
    explored = 0
    while True:
        unresolved = [point for point in points if len(domains[point]) > 1]
        if not unresolved:
            # Propagation ensures degree two; premature-loop checks ensure
            # all traces belong to the same connected component.
            logger.info("Completed traces after %d guesses", explored)
            return {point: next(iter(domains[point])) for point in points}
        point = min(unresolved, key=lambda item: len(domains[item]))
        choices = [trace for trace in trace_types if trace in domains[point]]
        decisions.append((point, choices, len(trail)))

        while decisions:
            point, choices, checkpoint = decisions[-1]
            while len(trail) > checkpoint:
                changed_point, previous = trail.pop()
                domains[changed_point] = previous
            if not choices:
                decisions.pop()
                continue
            choice = choices.pop()
            restrict(point, frozenset((choice,)))
            explored += 1
            if explored % 1000 == 0:
                logger.info(
                    "DFS: %d guesses, %d decisions deep", explored, len(decisions)
                )
            # The chosen cell changed before propagation, so seed its neighbors.
            affected = [point] + [
                neighbor
                for neighbor in neighbors[point].values()
                if neighbor in domains
            ]
            if viable(affected):
                break
        else:
            raise ValueError("No arrangement connects every trace in one loop")


def complete_traces(grid):
    """Apply a complete solution only after finding a single valid loop."""
    solution = follow_trace(grid)
    for point, trace in solution.items():
        grid.set_point(point, trace)


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    # 4087380837 Too Low
    # 4856552956 Too Low
    # 8263779877 Too High
    grid = Grid(input_value, use_overrides=False)
    grid.clear_neighbor_cache()
    identify_traces(grid)
    if part == 2:
        complete_traces(grid)
    print_time = evaluate_traces(grid)
    # print(grid)
    return print_time


YEAR = 2026
DAY = 9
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
