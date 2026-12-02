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
    # ------------------------------------------------------------------
    def signup(self) -> dict | None:
        """Register a new user with mandatory profile creation."""
        print("\n" + "=" * 40)
        print("           KU ROOMIE - SIGN UP")
        print("=" * 40)

        users = self.load_users()

        while True:
            student_id = self._input_student_id()
            if self.find_user(student_id, users) is not None:
                print("This Student ID is already registered.")
                retry = input("Try another ID? (y/n): ").strip().lower()
                if retry != "y":
                    print("Sign up cancelled.")
                    return None
            else:
                break

        password = self._input_password()
        name = self._input_non_empty("Name: ")
        gender = self._input_gender()
        age = self._input_int_range("Age (17-100): ", 17, 100)
        nationality = self._input_non_empty("Nationality: ")
        major = self._input_non_empty("Major: ")
        languages = self._input_languages()
        allergy = self._input_allergy()
        lifestyle = self._input_lifestyle()
        priority_top3 = self._input_priorities()

        new_user = {
            "student_id": student_id,
            "password": password,
            "name": name,
            "gender": gender,
            "age": age,
            "nationality": nationality,
            "major": major,
            "languages": languages,
            "allergy": allergy,
            **lifestyle,
            "priority_top3": priority_top3,
        }

        users.append(new_user)
        self.save_users(users)
        print(f"\nWelcome, {name}! Your account and profile have been created.")
        return new_user

    def login(self) -> dict | None:
        """Authenticate a user and return the user dict, or None if cancelled."""
        print("\n" + "=" * 40)
        print("            KU ROOMIE - LOGIN")
        print("=" * 40)

        users = self.load_users()
        if not users:
            print("No registered users found. Please sign up first.")
            return None

        while True:
            student_id = input("Student ID (or 'x' to cancel): ").strip()
            if student_id.lower() == "x":
                print("Login cancelled.")
                return None

            password = input("Password: ").strip()
            user = self.find_user(student_id, users)

            if user is not None and user.get("password") == password:
                print(f"\nLogin successful! Welcome back, {user['name']}.")
                return user

            print("Invalid Student ID or password. Please try again.\n")

    def view_profile(self, user: dict) -> None:
        """Display the current user's profile information."""
        print("\n" + "=" * 40)
        print("            MY PROFILE")
        print("=" * 40)
        print(f"Student ID   : {user['student_id']}")
        print(f"Name         : {user['name']}")
        print(f"Gender       : {user['gender']}")
        print(f"Age          : {user['age']}")
        print(f"Nationality  : {user['nationality']}")
        print(f"Major        : {user['major']}")
        print(f"Languages    : {', '.join(user.get('languages', []))}")
        print(f"Allergy      : {user.get('allergy', 'none')}")

        print("\n--- Lifestyle Preferences ---")
        for criterion in CRITERIA:
            score = user.get(criterion, 3)
            label = CRITERIA_LABELS[criterion]
            desc = QUESTIONS[criterion][1][score - 1] if 1 <= score <= 5 else "N/A"
            print(f"{label:23s}: {score}/5 ({desc})")

        priorities = [CRITERIA_LABELS.get(c, c) for c in user.get("priority_top3", [])]
        print(f"\nTop 3 Priorities : {', '.join(priorities)}")

    def edit_profile(self, user: dict) -> dict:
        """Edit specific profile fields and save changes to data/users.json."""
        users = self.load_users()
        target = self.find_user(user["student_id"], users)
        if target is None:
            print("Error: User record not found.")
            return user

        while True:
            print("\n" + "=" * 40)
            print("           EDIT PROFILE")
            print("=" * 40)
            print("1. Password")
            print("2. Name")
            print("3. Gender")
            print("4. Age")
            print("5. Nationality")
            print("6. Major")
            print("7. Languages")
            print("8. Allergy")
            print("9. Lifestyle Questionnaire")
            print("10. Top 3 Priorities")
            print("0. Save & Back")

            choice = self._input_int_range("\nSelect field to edit (0-10): ", 0, 10)

            if choice == 0:
                break
            elif choice == 1:
                target["password"] = self._input_password("New password (min 4 chars): ")
            elif choice == 2:
                target["name"] = self._input_non_empty("New name: ")
            elif choice == 3:
                target["gender"] = self._input_gender()
            elif choice == 4:
                target["age"] = self._input_int_range("New age (17-100): ", 17, 100)
            elif choice == 5:
                target["nationality"] = self._input_non_empty("New nationality: ")
            elif choice == 6:
                target["major"] = self._input_non_empty("New major: ")
            elif choice == 7:
                target["languages"] = self._input_languages()
            elif choice == 8:
                target["allergy"] = self._input_allergy()
            elif choice == 9:
                target.update(self._input_lifestyle())
            elif choice == 10:
                target["priority_top3"] = self._input_priorities()

            self.save_users(users)
            user.update(target)
            print("Profile updated and saved.")

        return user

    def delete_profile(self, user: dict) -> bool:
        """Delete the current user's account after confirmation. Returns True if deleted."""
        print("\n" + "=" * 40)
        print("          DELETE PROFILE")
        print("=" * 40)
        print("Warning: This action will permanently delete your account.")

        confirm = input("Type 'DELETE' to confirm (or anything else to cancel): ").strip()
        if confirm != "DELETE":
            print("Account deletion cancelled.")
            return False

        password = input("Enter your password to verify: ").strip()
        if password != user.get("password"):
            print("Incorrect password. Account deletion cancelled.")
            return False

        users = self.load_users()
        updated_users = [u for u in users if u.get("student_id") != user["student_id"]]
        self.save_users(updated_users)
        print("Your account has been deleted.")
        return True

    def profile_menu(self, user: dict) -> dict | None:
        """Profile management menu. Returns updated user dict, or None if deleted."""
        while True:
            print("\n" + "=" * 40)
            print("     KU ROOMIE - PROFILE MANAGEMENT")
            print("=" * 40)
            print("1. View My Profile")
            print("2. Edit My Profile")
            print("3. Delete My Account")
            print("0. Back to Main Menu")

            choice = self._input_int_range("\nSelect an option (0-3): ", 0, 3)

            if choice == 1:
                self.view_profile(user)
            elif choice == 2:
                user = self.edit_profile(user)
            elif choice == 3:
                if self.delete_profile(user):
                    return None
            elif choice == 0:
                return user


# ----------------------------------------------------------------------
# Module-level public API required by other modules and main.py
# ----------------------------------------------------------------------
_manager = UserManager()


def load_users() -> list[dict]:
    """Return all registered user dicts from data/users.json."""
    return _manager.load_users()


def save_users(users: list[dict]) -> None:
    """Persist user list changes back to data/users.json."""
    _manager.save_users(users)


def login() -> dict | None:
    """Prompt user login and return the authenticated user dict (or None)."""
    return _manager.login()


def signup() -> dict | None:
    """Prompt user registration with mandatory profile creation."""
    return _manager.signup()


def profile_menu(user: dict) -> dict | None:
    """Run the profile management menu for the logged-in user."""
    return _manager.profile_menu(user)


if __name__ == "__main__":
    # Standalone test entry point for User Management
    current_user = None
    while True:
        print("\n=== User Management Test Menu ===")
        if current_user is None:
            print("1. Sign Up")
            print("2. Login")
            print("0. Exit")
            sel = UserManager._input_int_range("Select: ", 0, 2)
            if sel == 1:
                current_user = signup()
            elif sel == 2:
                current_user = login()
            elif sel == 0:
                break
        else:
            print(f"Logged in as: {current_user['name']} ({current_user['student_id']})")
            print("1. Profile Management")
            print("2. Logout")
            print("0. Exit")
            sel = UserManager._input_int_range("Select: ", 0, 2)
            if sel == 1:
                current_user = profile_menu(current_user)
            elif sel == 2:
                current_user = None
                print("Logged out.")
            elif sel == 0:
                break
