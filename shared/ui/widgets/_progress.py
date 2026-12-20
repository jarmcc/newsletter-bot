from collections.abc import Callable
from typing import Any, ParamSpec, TypeVar

from tqdm import tqdm as _tqdm

from .. import constants

P = ParamSpec("P")
T = TypeVar("T")

DEFAULT_BAR_FORMAT = (
    " " * constants.CENTER_MARGIN +
    "{desc}: {percentage:3.0f}%|{bar}| {n}/{total} {unit}s "
    "[{elapsed} elapsed, ~{remaining} left]"
)


def app_tqdm(*args: Any, **kwargs: Any) -> Any:
    kwargs.setdefault("ncols", constants.CONTENT_WIDTH + constants.CENTER_MARGIN)
    kwargs.setdefault("bar_format", DEFAULT_BAR_FORMAT)
    return _tqdm(*args, **kwargs)


def run_with_spinner(message: str, func: Callable[P, T], *args: P.args, **kwargs: P.kwargs) -> T:
    import itertools
    import sys
    import threading
    import time

    stop_event = threading.Event()
    spinner_margin = " " * constants.CENTER_MARGIN

    def _spinner():
        for char in itertools.cycle("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"):
            if stop_event.is_set():
                break
            line = f"{spinner_margin}  {char}  {message}"
            sys.stdout.write("\r" + line)
            sys.stdout.flush()
            time.sleep(constants.SPINNER_INTERVAL_SECONDS)
        clear_width = (
            len(spinner_margin)
            + len(message)
            + constants.SPINNER_DECORATION_WIDTH
            + constants.SPINNER_CLEAR_PADDING
        )
        sys.stdout.write("\r" + " " * clear_width + "\r")

    t = threading.Thread(target=_spinner)
    t.start()
    try:
        result = func(*args, **kwargs)
    finally:
        stop_event.set()
        t.join()
    return result