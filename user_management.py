"""
User Management Module (Suho)
- Sign up (mandatory profile creation)
- Login (returns the logged-in user dict)
- View / Edit / Delete personal profile
- Input validation and JSON persistence (data/users.json)

Team Rules Followed:
- Uses `student_id` as the primary key for every user.
- Only this module reads or writes `data/users.json`; other modules use `load_users()`.
- Uses `Path(__file__).parent / "data"` for portable file paths.
"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
USERS_FILE = DATA_DIR / "users.json"

CRITERIA = [
    "sleep_schedule",
    "cleanliness",
    "noise_sensitivity",
    "study_habit",
    "temperature_pref",
]

CRITERIA_LABELS = {
    "sleep_schedule": "Sleep Schedule",
    "cleanliness": "Cleanliness",
    "noise_sensitivity": "Noise Sensitivity",
    "study_habit": "Study Habit",
    "temperature_pref": "Temperature Preference",
}

QUESTIONS = {
    "sleep_schedule": (
        "What is your sleep schedule?",
        ["Early bird", "Rather early", "Flexible", "Rather late", "Night owl"],
    ),
    "cleanliness": (
        "How important is cleanliness to you?",
        [
            "Not important",
            "Slightly important",
            "Neutral",
            "Important",
            "Very important",
        ],
    ),
    "noise_sensitivity": (
        "How sensitive are you to noise?",
        [
            "Not sensitive",
            "Slightly sensitive",
            "Neutral",
            "Sensitive",
            "Very sensitive",
        ],
    ),
    "study_habit": (
        "Where do you usually study?",
        [
            "Always outside the room",
            "Mostly outside",
            "Both",
            "Mostly inside",
            "Always inside the room",
        ],
    ),
    "temperature_pref": (
        "What room temperature do you prefer?",
        ["Very cool", "Cool", "Moderate", "Warm", "Very warm"],
    ),
}


class UserManager:
    """Manages user accounts, authentication, and profile CRUD operations."""

    def __init__(self, users_file: Path = USERS_FILE):
        self.users_file = Path(users_file)

    # ------------------------------------------------------------------
    # Data persistence
    # ------------------------------------------------------------------
    def load_users(self) -> list[dict]:
        """Load all users from data/users.json. Returns [] if missing or invalid."""
        try:
            with open(self.users_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_users(self, users: list[dict]) -> None:
        """Save the full user list to data/users.json."""
        self.users_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.users_file, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=2)

    def find_user(self, student_id: str, users: list[dict] | None = None) -> dict | None:
        """Find and return a user dict by primary key `student_id`."""
        if users is None:
            users = self.load_users()
        for user in users:
            if user.get("student_id") == student_id:
                return user
        return None

    # ------------------------------------------------------------------
    # Input validation helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _input_non_empty(prompt: str) -> str:
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("Input cannot be empty. Please try again.")

    @staticmethod
    def _input_int_range(prompt: str, minimum: int, maximum: int) -> int:
        while True:
            raw = input(prompt).strip()
            try:
                value = int(raw)
                if minimum <= value <= maximum:
                    return value
                print(f"Please enter a number between {minimum} and {maximum}.")
            except ValueError:
                print("Invalid input. Please enter an integer.")

    @staticmethod
    def _input_student_id() -> str:
        while True:
            student_id = input("Student ID (digits only, e.g., 2024123456): ").strip()
            if student_id.isdigit() and len(student_id) >= 8:
                return student_id
            print("Invalid Student ID. Please enter at least 8 digits (numbers only).")

    @staticmethod
    def _input_password(prompt: str = "Password (at least 4 characters): ") -> str:
        while True:
            password = input(prompt).strip()
            if len(password) >= 4:
                return password
            print("Password must be at least 4 characters long.")

    @staticmethod
    def _input_gender() -> str:
        while True:
            gender = input("Gender (M/F): ").strip().upper()
            if gender in ("M", "F"):
                return gender
            print("Invalid input. Please enter 'M' or 'F'.")

    @staticmethod
    def _input_languages() -> list[str]:
        while True:
            raw = input("Spoken languages (comma-separated, e.g., Korean, English): ").strip()
            langs = []
            for item in raw.split(","):
                cleaned = item.strip()
                if cleaned and cleaned not in langs:
                    langs.append(cleaned)
            if langs:
                return langs
            print("Please enter at least one language.")

    @staticmethod
    def _input_allergy() -> str:
        raw = input("Allergy / health info (press Enter for 'none'): ").strip()
        return raw if raw else "none"

    def _input_lifestyle(self) -> dict[str, int]:
        print("\n----- Lifestyle Questionnaire (Required) -----")
        answers = {}
        for idx, criterion in enumerate(CRITERIA, start=1):
            question, options = QUESTIONS[criterion]
            print(f"\nQ{idx}. {question}")
            for opt_num, opt_label in enumerate(options, start=1):
                print(f"  {opt_num}. {opt_label}")
            answers[criterion] = self._input_int_range("Select (1-5): ", 1, 5)
        return answers

    def _input_priorities(self) -> list[str]:
        print("\n----- Top 3 Matching Priorities -----")
        for idx, criterion in enumerate(CRITERIA, start=1):
            print(f"  {idx}. {CRITERIA_LABELS[criterion]}")

        priorities: list[str] = []
        while len(priorities) < 3:
            choice = self._input_int_range(
                f"Priority {len(priorities) + 1} (1-5): ", 1, 5
            )
            selected = CRITERIA[choice - 1]
            if selected in priorities:
                print("Already selected. Please choose a different criterion.")
                continue
            priorities.append(selected)
        return priorities

    # ------------------------------------------------------------------
    # Core features: Sign up, Login, View, Edit, Delete
