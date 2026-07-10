"""
timer.py — a general-purpose timer you can drop into any Python project.

No dependencies (stdlib only), so it works anywhere: scripts, servers,
notebooks, games, TUIs, CLIs, etc.

Supports three ways of using it:

1. As a countdown / stopwatch object you control manually:

    t = Timer(60)              # 60-second countdown
    t.start()
    ...
    t.tick()                   # call this periodically (in a loop, a UI
                                # refresh, etc.) to update .remaining
    print(t.formatted())       # "00:42"

2. As a context manager, to measure how long a block of code takes:

    with Timer.measure() as t:
        do_something_slow()
    print(f"took {t.elapsed:.2f}s")

3. As a decorator, to measure how long a function takes every time it runs:

    @Timer.timed
    def my_function():
        ...
"""

from __future__ import annotations

import functools
import time
from typing import Callable, Optional


class Timer:
    """A countdown or stopwatch timer.

    - Create with a duration for a *countdown* (counts down to 0).
    - Create with duration=None (or call Timer.stopwatch()) for a *stopwatch*
      (counts up indefinitely).

    All time math uses time.monotonic(), so it's immune to system clock
    changes and stays accurate regardless of how often tick() is called.
    """

    def __init__(self, duration: Optional[float] = None,
                 on_finish: Optional[Callable[[], None]] = None):
        """
        duration:  seconds to count down from. None = stopwatch (counts up).
        on_finish: optional callback fired once, exactly when a countdown
                   reaches zero (ignored in stopwatch mode).
        """
        self.duration = duration
        self.is_countdown = duration is not None
        self.remaining = duration if self.is_countdown else 0.0
        self.elapsed = 0.0
        self.running = False
        self.on_finish = on_finish
        self._finished_fired = False
        self._last_tick: Optional[float] = None

    # -- construction helpers -------------------------------------------------

    @classmethod
    def stopwatch(cls) -> "Timer":
        """Create a count-up timer (no fixed duration)."""
        return cls(duration=None)

    @classmethod
    def countdown(cls, seconds: float,
                  on_finish: Optional[Callable[[], None]] = None) -> "Timer":
        """Create a count-down timer. Equivalent to Timer(seconds, on_finish)."""
        return cls(duration=seconds, on_finish=on_finish)

    # -- controls --------------------------------------------------------------

    def start(self) -> "Timer":
        """Start or resume the timer. Returns self, so you can chain: Timer(60).start()"""
        if not self.running and (not self.is_countdown or self.remaining > 0):
            self.running = True
            self._last_tick = time.monotonic()
        return self

    def pause(self) -> "Timer":
        """Pause the timer (keeps current elapsed/remaining time)."""
        if self.running:
            self.tick()
            self.running = False
            self._last_tick = None
        return self

    def toggle(self) -> "Timer":
        """Start if paused, pause if running. Handy for a single keybinding/button."""
        self.pause() if self.running else self.start()
        return self

    def reset(self, new_duration: Optional[float] = None) -> "Timer":
        """Reset back to the start. Optionally set a new duration (countdown mode)."""
        if new_duration is not None:
            self.duration = new_duration
            self.is_countdown = True
        self.remaining = self.duration if self.is_countdown else 0.0
        self.elapsed = 0.0
        self.running = False
        self._finished_fired = False
        self._last_tick = None
        return self

    def adjust_duration(self, delta: float) -> "Timer":
        """Change the countdown target by delta seconds (e.g. +30, -10)."""
        if self.is_countdown:
            self.duration = max(0.0, (self.duration or 0.0) + delta)
            if not self.running:
                self.remaining = self.duration
        return self

    # -- the actual clock --------------------------------------------------

    def tick(self) -> None:
        """Advance the clock. Call this periodically: in a loop, a UI refresh,
        a game frame, etc. Everything else (remaining/elapsed/is_finished)
        only updates when you call this."""
        if not self.running:
            return
        now = time.monotonic()
        dt = now - self._last_tick
        self._last_tick = now
        self.elapsed += dt

        if self.is_countdown:
            self.remaining = max(0.0, self.remaining - dt)
            if self.remaining <= 0:
                self.running = False
                if not self._finished_fired:
                    self._finished_fired = True
                    if self.on_finish:
                        self.on_finish()

    # -- reading the state ---------------------------------------------------

    @property
    def is_finished(self) -> bool:
        return self.is_countdown and self.remaining <= 0

    def formatted(self, source: Optional[float] = None) -> str:
        """MM:SS (or HH:MM:SS past an hour). Defaults to remaining time in
        countdown mode, or elapsed time in stopwatch mode."""
        if source is None:
            source = self.remaining if self.is_countdown else self.elapsed
        total = int(round(source))
        hours, rem = divmod(total, 3600)
        minutes, seconds = divmod(rem, 60)
        if hours:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"

    def __repr__(self) -> str:
        state = "running" if self.running else "paused"
        shown = self.formatted()
        return f"<Timer {shown} ({state})>"

    # -- context manager: `with Timer.measure() as t: ...` -------------------

    def __enter__(self) -> "Timer":
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.pause()

    @classmethod
    def measure(cls) -> "Timer":
        """Convenience constructor for use as a context manager:

            with Timer.measure() as t:
                do_work()
            print(t.elapsed)
        """
        return cls.stopwatch()

    # -- decorator: `@Timer.timed` --------------------------------------------

    @staticmethod
    def timed(func: Callable) -> Callable:
        """Decorator that prints how long a function took to run, each call.

            @Timer.timed
            def slow_function():
                ...
        """
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with Timer.measure() as t:
                result = func(*args, **kwargs)
            print(f"[timer] {func.__name__} took {t.elapsed:.4f}s")
            return result
        return wrapper


# --------------------------------------------------------------------------
# Example usage / quick self-test when run directly: `python timer.py`
# --------------------------------------------------------------------------
if __name__ == "__main__":
    # 1. Manual countdown
    print("-- countdown demo --")
    t = Timer.countdown(3, on_finish=lambda: print("countdown finished!"))
    t.start()
    while not t.is_finished:
        t.tick()
        print(t.formatted(), end="\r")
        time.sleep(0.5)
    print()

    # 2. Context manager
    print("-- context manager demo --")
    with Timer.measure() as elapsed_timer:
        time.sleep(1)
    print(f"that block took {elapsed_timer.elapsed:.2f}s")

    # 3. Decorator
    print("-- decorator demo --")
    @Timer.timed
    def example_work():
        time.sleep(0.3)

    example_work()
