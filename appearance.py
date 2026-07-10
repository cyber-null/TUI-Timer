"""
appearance.py — visual settings for the Timer app, in one place.

Edit this file to change themes, time format, or display size without
touching main.py.
"""

# Themes to cycle through with the "theme" keybinding (see keybind.py).
# Must be names Textual recognizes. Run this to see all built-in options:
#   python -c "from textual.app import App; print(list(App().available_themes))"
THEMES = [
    "textual-dark",
    "textual-light",
    "nord",
    "gruvbox",
    "dracula",
    "tokyo-night",
    "catppuccin-mocha",
    "solarized-dark",
]

DEFAULT_THEME = "textual-dark"

# Time format shown on the countdown display.
#   "auto"    -> "MM:SS", switching to "HH:MM:SS" past one hour (default)
#   "mm:ss"   -> always "MM:SS" (minutes fold hours in, e.g. 90m -> "90:00")
#   "hh:mm:ss"-> always "HH:MM:SS"
TIME_FORMAT = "auto"

# Text style applied to the big digits display.
# Options: "bold", "italic", "bold italic", "none"
DIGITS_STYLE = "bold"

# Size of the timer box on screen: "small", "medium", or "large".
# (Terminals control the actual font — this changes the padding/border
# around the digits to make the whole display feel bigger or smaller.)
DIGIT_SIZE = "medium"


def format_time(seconds: float, fmt: str = TIME_FORMAT) -> str:
    """Format a duration in seconds according to the TIME_FORMAT setting."""
    total = int(round(max(0.0, seconds)))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)

    if fmt == "hh:mm:ss":
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    if fmt == "mm:ss":
        total_minutes = hours * 60 + minutes
        return f"{total_minutes:02d}:{secs:02d}"

    # "auto"
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
