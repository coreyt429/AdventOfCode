"""
Advent Of Code 2026 day 5

"""

# import system modules
import logging
import argparse
from itertools import product
from heapq import heappush, heappop

# import my modules
from aoc import AdventOfCode  # pylint: disable=import-error

TEMPLATE_VERSION = "20251203"

logging.basicConfig(
    level=logging.INFO, format="%(levelname)s:%(filename)s:%(lineno)d - %(message)s"
)
logger = logging.getLogger(__name__)


class FancyMicrowave:
    """Class representing a fancy microwave."""

    def __init__(self, button_strings):
        self.buttons = {}
        self.display = "0"
        self._load_buttons(button_strings)
        self.button_cache = {}

    def reset(self, display="0"):
        """Reset the microwave display and buttons."""
        self.display = display

    def _load_buttons(self, button_strings):
        """Load buttons from a string representation."""
        logger.debug("Loading buttons: %s", button_strings)
        for button_string in button_strings.split(" "):
            self.buttons[button_string] = self._parse_button_string(button_string)

    def _parse_button_string(self, button_string):
        """Parse a button string into its internal representation."""
        string = button_string.replace("[", "").replace("]", "")
        logger.debug("Parsing button string: %s", string)
        retval = {"label": button_string, "pressed": False}
        if string.isdigit():
            retval = {"function": self._append, "params": [string]}

        if "*" in string:
            val_a = int(string.replace("*", ""))
            retval = {"function": self._multiply, "params": [val_a]}

        if "/" in string:
            val_a = int(string.replace("/", ""))
            retval = {"function": self._divide, "params": [val_a]}

        if "->" in string:
            old, new = string.split("->")
            retval = {"function": self._replace, "params": [old, new]}

        if string == "oct":
            retval = {"function": self._to_oct, "params": []}

        if string == "bksp":
            retval = {"function": self._backspace, "params": []}

        return retval

    def _append(self, string):
        """Append a string to the microwave display."""
        if self.display == "0":
            self.display = string
        else:
            self.display += string

    def _multiply(self, val):
        """Multiply the microwave display by a value."""
        self.display = str(int(self.display) * val)

    def _divide(self, val):
        """Divide the microwave display by a value."""
        self.display = str(int(self.display) // val)

    def _replace(self, old, new):
        """Replace part of the microwave display with a new value."""
        self.display = self.display.replace(old, new)

    def _to_oct(self):
        """Convert the microwave display to octal."""
        self.display = oct(int(self.display))[2:]

    def _backspace(self):
        """Remove the last character from the microwave display."""
        if len(self.display) > 1:
            self.display = self.display[:-1]
        else:
            self.display = "0"

    def button_press(self, button):
        """Simulate pressing a button on the microwave."""
        if button in self.buttons:
            data = self.buttons[button]
            function = data["function"]
            params = data["params"]
            function(*params)


def dfs_button_presses(microwave):
    """
    Perform a depth-first search of button presses on the microwave
    to find all unique display values.
    """
    seen = set()
    heap = []
    values = set()
    # push start states
    for button in microwave.buttons.keys():
        heappush(heap, (0, button, "0"))

    while heap:
        button_presses, next_button, display = heappop(heap)
        logger.debug(
            "Popped from heap: button_presses=%s, next_button=%s, display=%s",
            button_presses,
            next_button,
            display,
        )
        if (next_button, display) in seen:
            continue
        seen.add((next_button, display))
        microwave.reset(display=display)
        if next_button is not None:
            microwave.button_press(next_button)
            if len(microwave.display) > 4:
                logger.debug(
                    "Display exceeded 4 characters, skipping this state: %s",
                    microwave.display,
                )
                continue
            if microwave.display == display:
                logger.debug(
                    "Display did not change after pressing button: %s", next_button
                )
                continue
            values.add(int(microwave.display))
            for button in microwave.buttons.keys():
                heappush(heap, (button_presses + 1, button, microwave.display))
    return values


def solve(input_value, part):
    """
    Function to solve puzzle
    """
    microwave = FancyMicrowave(input_value[0])
    values = set()
    if part == 1:
        for combination in product(microwave.buttons.keys(), repeat=3):
            microwave.reset()
            for button in combination:
                microwave.button_press(button)
            logger.debug(
                "Combination pressed: %s, display: %s", combination, microwave.display
            )
            values.add(int(microwave.display))
    else:
        values = dfs_button_presses(microwave)

    logger.debug("Unique values obtained: %s", values)
    return sum(values)


YEAR = 2026
DAY = 5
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
