"""
keybind.py — all keyboard shortcuts for the Timer app, in one place.

Edit this file to remap any shortcut without touching main.py.

Each entry is (key, action_name, description_shown_in_footer).
`action_name` must match a method called `action_<name>` on the App
(defined in main.py), OR a built-in Textual action (like
"command_palette", which Textual's App class already implements).

Action names can take arguments using this syntax: "action_name(30)"
-> Textual calls action_name(30). That's how +30s/-30s work below.
"""

BINDINGS = [
    ("ctrl+p", "command_palette", "Palette"),
    ("t", "cycle_theme", "Theme"),
    ("space", "toggle_timer", "Play/Pause"),
    ("r", "reset_timer", "Reset"),
    ("up", "adjust_timer(30)", "+30s"),
    ("down", "adjust_timer(-30)", "-30s"),
    ("right", "adjust_timer(60)", "+1m"),
    ("left", "adjust_timer(-60)", "-1m"),
    ("q", "quit", "Quit"),
]

# If True, pressing any digit key (0-9) jumps the timer straight to that
# many minutes (0 is treated as 10, like an old microwave keypad).
# Set to False to disable this behavior entirely.
NUMBER_KEYS_SET_MINUTES = True
