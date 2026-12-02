"""
User Management Module (Suho)
- Sign up
- Login
- View / Edit / Delete personal profile
- Input validation and JSON persistence (data/users.json)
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

# 질문 5개로 개인의 특성 파악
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


# -------------------------------------------------------------------
# 유저 데이터 입력/조회 (회원가입 + 로그인)
# -------------------------------------------------------------------
class UserManager:

    def __init__(self, users_file: Path = USERS_FILE):
        self.users_file = Path(users_file)

    # users.json을 읽어서 리스트로 반환
    def load_users(self) -> list[dict]:
        try:
            with open(self.users_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    # 전체 유저 리스트를 data/users.json에 저장
    def save_users(self, users: list[dict]) -> None:
        self.users_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.users_file, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=2)

    # student_id가 일치하는 사용자 딕셔너리가 있으면 반환하고 없으면 None
    def find_user(self, student_id: str, users: list[dict] | None = None) -> dict | None:
        if users is None:
            users = self.load_users()
        for user in users:
            if user.get("student_id") == student_id:
                return user
        return None

    # -------------------------------------------------------------------
    # 특성값 입력받기
    # -------------------------------------------------------------------

    # 공백, 빈값 넣으면 다시 입력받도록
    @staticmethod
    def _input_non_empty(prompt: str) -> str:
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("Input cannot be empty. Please try again.")

    # 문자 입력하거나 지정 범위 탈출하면 다시 입력받도록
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

    # 학번 8자리 이상 숫자인지 검증
    @staticmethod
    def _input_student_id() -> str:
        while True:
            student_id = input("Student ID (digits only, e.g., 2024123456): ").strip()
            if student_id.isdigit() and len(student_id) >= 8:
                return student_id
            print("Invalid Student ID. Please enter at least 8 digits (numbers only).")

    # 비번 4글자 이상인지 검증
    @staticmethod
    def _input_password(prompt: str = "Password (at least 4 characters): ") -> str:
        while True:
            password = input(prompt).strip()
            if len(password) >= 4:
                return password
            print("Password must be at least 4 characters long.")

    # 성별 입력할때 소문자 입력해도 대문자로 바꾸고 M, F 이외의 입력은 불가하도록
    @staticmethod
    def _input_gender() -> str:
        while True:
            gender = input("Gender (M/F): ").strip().upper()
            if gender in ("M", "F"):
                return gender
            print("Invalid input. Please enter 'M' or 'F'.")

    # 사용 언어 입력받을때 쉼표로 구분된 문자열을 리스트로 변환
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

    # 입력값 없이 Enter 누르면 그냥 'none'으로 저장
    @staticmethod
    def _input_allergy() -> str:
        raw = input("Allergy / health info (press Enter for 'none'): ").strip()
        return raw if raw else "none"

    # 5개 기준 순서대로 출력하고 1-5점 점수 받기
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

    # 가장 중요한 3개 항목 순서대로 선택해서 리스트로 반환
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
