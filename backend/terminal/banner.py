"""Owner: Person C. Pre-generated ASCII art (pyfiglet locally, never at runtime). <= 78 columns."""

from terminal.render import paint

BANNER = [
    r" _   _    _    __  __ ___ ____     ____ ___   ____ _  ______ ___ _____",
    r"| \ | |  / \  |  \/  |_ _| __ )   / ___/ _ \ / ___| |/ /  _ \_ _|_   _|",
    r"|  \| | / _ \ | |\/| || ||  _ \  | |  | | | | |   | ' /| |_) | |  | |",
    r"| |\  |/ ___ \| |  | || || |_) | | |__| |_| | |___| . \|  __/| |  | |",
    r"|_| \_/_/   \_\_|  |_|___|____/   \____\___/ \____|_|\_\_|  |___| |_|",
]

# sand -> orange -> red, one style per line
GRADIENT = [("yellow",), ("yellow",), ("yellow", "bold"), ("red",), ("red", "bold")]


def banner(*, color: bool, indent: int = 2) -> list[str]:
    return [" " * indent + paint(line, *style, color=color) for line, style in zip(BANNER, GRADIENT)]
