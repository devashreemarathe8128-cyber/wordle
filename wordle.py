from datetime import date
import os

# Exactly 15 daily words (cycles automatically by date)
DAILY_WORDS = [
    "CRANE", "SLATE", "AUDIO", "PLANT", "BRAVE",
    "STONE", "LIGHT", "GRAPE", "CLOUD", "MUSIC",
    "SPARK", "TIGER", "OCEAN", "FLAME", "DREAM",
]

WORD_LENGTH = 5
MAX_GUESSES = 6
START_DATE = date(2026, 1, 1)

# ANSI color codes for terminal display
GREEN = "\033[42;97m"
YELLOW = "\033[43;30m"
GRAY = "\033[100;97m"
RESET = "\033[0m"
BOLD = "\033[1m"


def get_today_puzzle() -> tuple[int, date, str]:
    today = date.today()
    days_since_start = max(0, (today - START_DATE).days)
    word = DAILY_WORDS[days_since_start % len(DAILY_WORDS)]
    return days_since_start + 1, today, word


def evaluate_guess(guess: str, target: str) -> list[str]:
    """Two-pass Wordle evaluation to handle duplicate letters accurately."""
    result = ["absent"] * WORD_LENGTH
    remaining: dict[str, int] = {}

    for i in range(WORD_LENGTH):
        if guess[i] == target[i]:
            result[i] = "correct"
        else:
            remaining[target[i]] = remaining.get(target[i], 0) + 1

    for i in range(WORD_LENGTH):
        if result[i] == "correct":
            continue
        ch = guess[i]
        if remaining.get(ch, 0) > 0:
            result[i] = "present"
            remaining[ch] -= 1

    return result


def format_tile(letter: str, status: str) -> str:
    color = {"correct": GREEN, "present": YELLOW, "absent": GRAY}[status]
    return f"{color} {letter} {RESET}"


def render_board(history: list[tuple[str, list[str]]], key_states: dict[str, str]) -> None:
    print()
    for guess, evaluation in history:
        row = " ".join(format_tile(guess[i], evaluation[i]) for i in range(WORD_LENGTH))
        print(f"  {row}")

    for _ in range(MAX_GUESSES - len(history)):
        print("  " + " ".join("[ ]" for _ in range(WORD_LENGTH)))

    print("\n  Keyboard:")
    for row_letters in ("QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"):
        rendered = []
        for ch in row_letters:
            status = key_states.get(ch)
            if status:
                rendered.append(format_tile(ch, status))
            else:
                rendered.append(f" {ch} ")
        print("  " + "".join(rendered))
    print()


def play_wordle() -> None:
    if os.name == "nt":
        os.system("")  # Enable ANSI colors on Windows terminals

    puzzle_num, today, target_word = get_today_puzzle()
    print(f"{BOLD}wordle{RESET}  #{puzzle_num} ({today.isoformat()})")
    print(f"Guess the {WORD_LENGTH}-letter word in {MAX_GUESSES} tries.")

    priority = {"absent": 1, "present": 2, "correct": 3}
    history: list[tuple[str, list[str]]] = []
    key_states: dict[str, str] = {}

    while len(history) < MAX_GUESSES:
        render_board(history, key_states)
        guess = input(f"Guess {len(history) + 1}/{MAX_GUESSES}: ").strip().upper()

        if len(guess) != WORD_LENGTH or not (guess.isascii() and guess.isalpha()):
            print(f"Please enter a {WORD_LENGTH}-letter word (A-Z only).")
            continue

        evaluation = evaluate_guess(guess, target_word)
        history.append((guess, evaluation))

        for ch, status in zip(guess, evaluation):
            prev = key_states.get(ch)
            if prev is None or priority[status] > priority[prev]:
                key_states[ch] = status

        if guess == target_word:
            render_board(history, key_states)
            print(f"Splendid! You solved today's wordle in {len(history)}/{MAX_GUESSES}.")
            return

    render_board(history, key_states)
    print(f"Game over! Today's word was: {target_word}")


if __name__ == "__main__":
    play_wordle()
