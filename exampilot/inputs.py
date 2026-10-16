"""Keyboard input helpers. Each one keeps asking until the input is valid (NFR-02)."""


def get_text(prompt):
    """Ask for required text; empty answers are rejected."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  This field is required. Please enter a value.")


def get_optional_text(prompt):
    return input(prompt).strip()


def get_int(prompt, minimum=None, maximum=None):
    """Ask for a whole number within an optional range."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  Please enter a whole number (for example 4).")
            continue
        if minimum is not None and value < minimum:
            print(f"  The number must be at least {minimum}.")
        elif maximum is not None and value > maximum:
            print(f"  The number must be no greater than {maximum}.")
        else:
            return value


def get_choice(prompt, options):
    """Show numbered options; accept the number or the option name (any case)."""
    for i, option in enumerate(options, start=1):
        print(f"  {i}. {option}")
    while True:
        raw = input(prompt).strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        for option in options:
            if raw.lower() == option.lower():
                return option
        print(f"  Invalid choice. Please enter a number from 1 to {len(options)}.")


def confirm(prompt):
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("  Please type y or n.")
