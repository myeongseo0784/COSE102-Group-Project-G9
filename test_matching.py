import json
from pathlib import Path
from matching import matching_menu


# Run the matching module independently for testing.
# 매칭 모듈을 독립적으로 실행하여 테스트한다.
def main():
    data_path = Path(__file__).parent / "data" / "users.json"

    try:
        with open(data_path, "r", encoding="utf-8") as file:
            users = json.load(file)

    except FileNotFoundError:
        print("Error: users.json was not found.")
        return

    except json.JSONDecodeError:
        print("Error: Invalid JSON data.")
        return

    if not users:
        print("Error: No registered users.")
        return

    # Select the first student as a test user.
    # 첫 번째 학생을 테스트 사용자로 설정한다.
    current_user = users[0]

    print("=" * 40)
    print("       KU ROOMIE - TEST MODE")
    print("=" * 40)

    print(f"Total registered users: {len(users)}")
    print(f"Current user: {current_user['name']}")

    matching_menu(current_user, users)


# Execute only when this file is run directly.
# 이 파일을 직접 실행할 때만 main 함수를 실행한다.
if __name__ == "__main__":
    main()