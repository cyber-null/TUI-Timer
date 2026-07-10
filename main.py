"""
main.py — Textual TUI timer app.

Project layout:
    timer.py      – pure Timer logic (countdown/stopwatch), no UI code
    keybind.py    – every keyboard shortcut, editable on its own
    appearance.py – themes, time format, display size, editable on its own
    main.py       – this file: wires everything together

Run:
    python main.py            # 5 minute countdown (default)
    python main.py 10         # 10 minutes
    python main.py 90 --seconds

Controls (see keybind.py to remap):
    space       play/pause
    r           reset
    up/down     +/- 30 seconds
    left/right  +/- 1 minute
    1-9         jump straight to N minutes (0 = 10 minutes)
    t           cycle theme
    ctrl+p      command palette
    q           quit
"""

import sys

from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Digits, Header, Footer, Static

from timer import Timer
import keybind
import appearance

TICK_INTERVAL = 0.1  # seconds between UI refreshes


class TimerApp(App):
    CSS = f"""
    Screen {{
        align: center middle;
    }}

    #timer-box {{
        width: auto;
        height: auto;
        align: center middle;
        border: round $accent;
    }}

    #timer-box.size-small {{
        padding: 1 2;
    }}

    #timer-box.size-medium {{
        padding: 2 4;
    }}

    #timer-box.size-large {{
        padding: 4 8;
    }}

    Digits {{
        width: auto;
        color: $success;
        text-style: {appearance.DIGITS_STYLE if appearance.DIGITS_STYLE != "none" else ""};
    }}

    Digits.finished {{
        color: $error;
    }}

    #status {{
        content-align: center middle;
        color: $text-muted;
        margin-bottom: 1;
    }}

    #hint {{
        content-align: center middle;
        color: $text-muted;
        margin-top: 1;
    }}
    """

    # All shortcuts come from keybind.py — edit that file, not this one.
    BINDINGS = keybind.BINDINGS

    def __init__(self, duration: float):
        super().__init__()
        self.timer_logic = Timer.countdown(duration)
        self._themes = appearance.THEMES
        self._theme_index = (
            self._themes.index(appearance.DEFAULT_THEME)
            if appearance.DEFAULT_THEME in self._themes
            else 0
        )

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Vertical(id="timer-box", classes=f"size-{appearance.DIGIT_SIZE}"):
            yield Static("PAUSED", id="status")
            yield Digits(self._format(self.timer_logic.remaining), id="display")
            yield Static(
                "[1-9] set minutes   space play/pause   r reset   "
                "t theme   ctrl+p palette",
                id="hint",
            )
        yield Footer()

    def on_mount(self) -> None:
        self.theme = appearance.DEFAULT_THEME
        self.set_interval(TICK_INTERVAL, self.refresh_timer)

    # -- formatting, respecting appearance.py's TIME_FORMAT setting ----------
    def _format(self, seconds: float) -> str:
        return appearance.format_time(seconds, appearance.TIME_FORMAT)

    # -- rendering -------------------------------------------------------------
    def refresh_timer(self) -> None:
        self.timer_logic.tick()
        display = self.query_one("#display", Digits)
        status = self.query_one("#status", Static)

        display.update(self._format(self.timer_logic.remaining))

        if self.timer_logic.is_finished:
            status.update("TIME'S UP!")
            display.add_class("finished")
        elif self.timer_logic.running:
            status.update("RUNNING")
            display.remove_class("finished")
        else:
            status.update("PAUSED")
            display.remove_class("finished")

    # -- actions, wired up from keybind.py's BINDINGS list --------------------
    def action_toggle_timer(self) -> None:
        if self.timer_logic.is_finished:
            self.timer_logic.reset()
        self.timer_logic.toggle()
        self.refresh_timer()

    def action_reset_timer(self) -> None:
        self.timer_logic.reset()
        self.refresh_timer()

    def action_adjust_timer(self, delta: float) -> None:
        if not self.timer_logic.running:
            self.timer_logic.adjust_duration(delta)
            self.refresh_timer()

    def action_cycle_theme(self) -> None:
        self._theme_index = (self._theme_index + 1) % len(self._themes)
        self.theme = self._themes[self._theme_index]

    # "command_palette" needs no action_* method here — it's built into
    # Textual's App class already; keybind.py just binds a key to it.

    # -- number keys: press 1-9 (or 0) to jump straight to N minutes --------
    def on_key(self, event) -> None:
        if keybind.NUMBER_KEYS_SET_MINUTES and event.key.isdigit():
            digit = int(event.key)
            minutes = 10 if digit == 0 else digit
            self.timer_logic.reset(new_duration=minutes * 60)
            self.refresh_timer()


def parse_args() -> float:
    """CLI args: duration in minutes by default, or seconds with --seconds."""
    args = sys.argv[1:]
    seconds_mode = "--seconds" in args
    args = [a for a in args if a != "--seconds"]
    value = float(args[0]) if args else 5.0  # default: 5 minutes
    return value if seconds_mode else value * 60


if __name__ == "__main__":
    TimerApp(parse_args()).run()
