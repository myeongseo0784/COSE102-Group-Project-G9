# COSE102-Group-Project-G9

# KU Roomie — Dormitory Roommate Matcher

**COSE102 Group 9 Project**

KU Roomie is a Python CLI application designed to help Korea University students (such as Anam Haksa residents) find compatible dormitory roommates based on lifestyle habits, priorities, and search filters, while also providing dormitory rules/facility info and community features.

## Team Members & Responsibilities

| Member | Module | Responsibilities |
| :--- | :--- | :--- |
| **Jo Suho** | `user_management.py` | Sign up (with mandatory profile creation), login, view/edit/delete profile, input validation, `users.json` management (`load_users()`, `login()`), `README.md` |
| **Kim Youngseong** | `matching.py` | Lifestyle questionnaire, weighted compatibility scoring, Top-N ranking, filtered candidate search |
| **Dang Hong Anh (Evelyn)** | `dorm_info.py` | Dormitory rules, washing machine & cooking area info, keyword search |
| **Bae Myeongseo** | `community.py` | Notice board, lost and found, roommate request & matching status, login notifications, `main.py` integration |

## Project Structure

```text
KU_Roomie/
├── main.py              # Entry point: main menu & module integration
├── user_management.py   # User authentication & profile management (Suho)
├── matching.py          # Lifestyle matching & ranking (Youngseong)
├── dorm_info.py         # Dormitory rules & facility info (Evelyn)
├── community.py         # Notice board, requests & notifications (Myeongseo)
├── data/
│   ├── users.json       # Sample & registered user profiles
│   ├── posts.json       # Dormitory notice board posts
│   ├── requests.json    # Roommate request records
│   └── dorm_info.json   # Dormitory rules and facility information
├── requirements.txt     # External dependencies (None — Python standard library only)
├── README.md            # Project overview and usage guide
└── .gitignore           # Ignored files (e.g., __pycache__/)
```

## Requirements

- **Python 3.10+**
- **External packages**: No external packages required (uses only Python standard library modules: `json`, `pathlib`, `datetime`).

## How to Run

1. Clone the repository:
   ```bash
   git clone [https://github.com/myeongseo0784/COSE102-Group-Project-G9.git](https://github.com/myeongseo0784/COSE102-Group-Project-G9.git)
   cd COSE102-Group-Project-G9
   ```
2. (Optional) Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application from any directory:
   ```bash
   python main.py
   ```

## Key Features

- **User Management**: Mandatory lifestyle profile creation during sign-up, `student_id`-based authentication, and full profile viewing, editing, and deletion.
- **Roommate Matching**: 5-factor lifestyle survey (`sleep_schedule`, `cleanliness`, `noise_sensitivity`, `study_habit`, `temperature_pref`), Top-3 priority weighting, mutual compatibility scoring, and multi-criteria filtering (age, nationality, major, language, minimum score).
- **Dormitory Information**: Quick lookup and keyword search for KU dormitory rules, laundry facilities, and cooking areas.
- **Community & Notifications**: Paginated dormitory notice board, roommate request workflow (`pending` / `accepted` / `rejected` / `cancelled`), and login notification alerts.
