import json
import os
import random
import re
from pathlib import Path

CHOICES = {"rock": "✊", "paper": "✋", "scissors": "✌️"}
BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}

STATS_FILE = Path("data/stats.json")
README_FILE = Path("README.md")
RESULT_FILE = Path("result.md")


def parse_choice(title):
    """'rps-rock' -> 'rock'. Returns None if the title is invalid."""
    match = re.fullmatch(r"rps-(rock|paper|scissors)", title.strip().lower())
    return match.group(1) if match else None


def play(player):
    """Returns (computer_choice, outcome) from the visitor's point of view."""
    computer = random.choice(list(CHOICES))
    if player == computer:
        return computer, "draw"
    if BEATS[player] == computer:
        return computer, "win"
    return computer, "lose"


def update_readme(stats):
    text = README_FILE.read_text(encoding="utf-8")
    block = (
        "<!-- RPS_START -->\n"
        f"**Visitors' record:** {stats['win']} wins | "
        f"{stats['lose']} losses | {stats['draw']} draws\n"
        "<!-- RPS_END -->"
    )
    new_text = re.sub(
        r"<!-- RPS_START -->.*?<!-- RPS_END -->",
        lambda m: block,
        text,
        flags=re.DOTALL,
    )
    README_FILE.write_text(new_text, encoding="utf-8")


def main():
    title = os.environ.get("ISSUE_TITLE", "")
    user = os.environ.get("ISSUE_USER", "someone")

    player = parse_choice(title)
    if player is None:
        RESULT_FILE.write_text(
            "Sorry, I couldn't understand that move. Please use the buttons in my README!",
            encoding="utf-8",
        )
        return

    computer, outcome = play(player)

    stats = json.loads(STATS_FILE.read_text(encoding="utf-8"))
    stats[outcome] += 1
    STATS_FILE.write_text(json.dumps(stats, indent=2), encoding="utf-8")

    update_readme(stats)

    messages = {
        "win": "You win! 🎉",
        "lose": "I win! 😎",
        "draw": "It's a draw! 🤝",
    }
    RESULT_FILE.write_text(
        f"Hi @{user}! You chose {CHOICES[player]}, I chose {CHOICES[computer]}.\n\n"
        f"**{messages[outcome]}**",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
