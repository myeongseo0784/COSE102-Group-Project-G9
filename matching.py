import community
import user_management

# Lifestyle criteria for roommate matching.
# 룸메이트 매칭에 사용할 생활 습관 항목.
CRITERIA = [
    "sleep_schedule",
    "cleanliness",
    "noise_sensitivity",
    "study_habit",
    "temperature_pref"
]

# Display names for lifestyle criteria.
# 생활 습관 항목의 화면 출력용 이름.
LABELS = {
    "sleep_schedule": "Sleep Schedule",
    "cleanliness": "Cleanliness",
    "noise_sensitivity": "Noise Sensitivity",
    "study_habit": "Study Habit",
    "temperature_pref": "Temperature Preference"
}

# Questions and answer options for the lifestyle survey.
# 생활 습관 설문조사의 질문과 선택지.
QUESTIONS = {
    "sleep_schedule": (
        "What is your sleep schedule?",
        ["Early bird", "Rather early", "Flexible",
         "Rather late", "Night owl"]
    ),

    "cleanliness": (
        "How important is cleanliness to you?",
        ["Not important", "Slightly important", "Neutral",
         "Important", "Very important"]
    ),

    "noise_sensitivity": (
        "How sensitive are you to noise?",
        ["Not sensitive", "Slightly sensitive", "Neutral",
         "Sensitive", "Very sensitive"]
    ),

    "study_habit": (
        "Where do you usually study?",
        ["Always outside the room", "Mostly outside",
         "Both", "Mostly inside", "Always inside the room"]
    ),

    "temperature_pref": (
        "What room temperature do you prefer?",
        ["Very cool", "Cool", "Moderate", "Warm", "Very warm"]
    )
}


class RoommateMatcher:

    # Initialize user data.
    # 현재 사용자와 전체 학생 정보를 저장한다.
    def __init__(self, current_user, users):
        self.current_user = current_user
        self.users = users

    # Display the current user's lifestyle.
    # 현재 사용자의 생활 습관을 출력한다.
    def show_lifestyle(self):
        print("\n===== My Lifestyle =====")
        print("Name:", self.current_user["name"])

        for criterion in CRITERIA:
            print(
                LABELS[criterion],
                ":",
                self.current_user[criterion]
            )

    # Assign weights based on the user's priorities.
    # 사용자의 우선순위에 따라 가중치를 설정한다.
    def get_weights(self, user):
        weights = {}

        # Set the default weight to 1.
        # 모든 항목의 기본 가중치를 1로 설정한다.
        for criterion in CRITERIA:
            weights[criterion] = 1

        priorities = user["priority_top3"]
        priority_weights = [3, 2, 1.5]

        # Apply weights according to priority order.
        # 우선순위에 따라 가중치를 적용한다.
        for i in range(len(priorities)):
            weights[priorities[i]] = priority_weights[i]

        return weights
    
    # Calculate a one-way compatibility score.
    # 한 사용자의 우선순위를 기준으로 적합도를 계산한다.
    def calculate_score(self, user, candidate):
        weights = self.get_weights(user)

        total_score = 0
        total_weight = 0

        for criterion in CRITERIA:
            difference = abs(user[criterion] - candidate[criterion])
            similarity = 1 - difference / 4

            # Apply the weight to each similarity score.
            # 각 항목의 유사도에 가중치를 곱한다.
            total_score += similarity * weights[criterion]
            total_weight += weights[criterion]

        return total_score / total_weight * 100
    
    # Calculate mutual compatibility using both users' priorities.
    # 두 사용자의 우선순위를 모두 고려하여 상호 적합도를 계산한다.
    def mutual_score(self, candidate):
        my_score = self.calculate_score(
            self.current_user, candidate
        )

        candidate_score = self.calculate_score(
            candidate, self.current_user
        )

        return (my_score + candidate_score) / 2
    
    # Filter candidates based on the user's preferences.
    # 사용자가 설정한 조건에 따라 후보자를 선별한다.
    def filter_candidates(self, filters=None):

        if filters is None:
            filters = {}

        candidates = []

        for user in self.users:

            # Exclude the current user.
            # 자기 자신을 제외한다.
            if user["student_id"] == self.current_user["student_id"]:
                continue

            # Include only users of the same gender.
            # 동일 성별의 사용자만 포함한다.
            if user["gender"] != self.current_user["gender"]:
                continue

            # Filter by age.
            # 나이 범위에 따라 필터링한다.
            if user["age"] < filters.get("min_age", 0):
                continue

            if user["age"] > filters.get("max_age", 100):
                continue

            # Filter by nationality.
            # 국적에 따라 필터링한다.
            nationality = filters.get("nationality", "")

            if nationality:
                if user["nationality"].lower() != nationality.lower():
                    continue

            # Filter by major.
            # 전공에 따라 필터링한다.
            major = filters.get("major", "")

            if major:
                if major.lower() not in user["major"].lower():
                    continue

            # Filter by language.
            # 사용 가능한 언어에 따라 필터링한다.
            language = filters.get("language", "")

            languages = [
                lang.lower() for lang in user["languages"]
            ]

            if language:
                if language.lower() not in languages:
                    continue

            candidates.append(user)
        
        candidates = [c for c in candidates
                      if community.get_status(c["student_id"]) == "available"]
        
        return candidates

    # Rank filtered candidates by compatibility.
    # 필터링된 후보자를 적합도 점수순으로 정렬한다.
    def rank_candidates(self, filters=None):

        if filters is None:
            filters = {}

        candidates = self.filter_candidates(filters)
        results = []

        for candidate in candidates:
            score = self.mutual_score(candidate)

            # Exclude candidates below the minimum score.
            # 최소 매칭 점수보다 낮은 후보자를 제외한다.
            if score < filters.get("min_score", 0):
                continue

            results.append((candidate, score))

        results.sort(key=lambda x: x[1], reverse=True)

        return results

    # Display ranked roommates and allow detailed inspection.
    # 룸메이트 추천 순위를 출력하고 상세 정보를 확인한다.
    def recommend(self, top_n=5, filters=None):
        results = self.rank_candidates(filters)

        print("\n===== Recommended Roommates =====")
        print(f"Matching candidates: {len(results)}")

        if not results:
            print("No matching candidates found.")
            print("Try changing your search filters.")
            return

        # Select the top N candidates or display all candidates.
        # 상위 N명 또는 전체 후보자를 선택한다.
        displayed = results[:top_n]

        for i, (candidate, score) in enumerate(
            displayed, start=1
        ):
            print(f"\nRank {i}")
            print(f"Name: {candidate['name']}")
            print(f"Age: {candidate['age']}")
            print(f"Major: {candidate['major']}")
            print(f"Nationality: {candidate['nationality']}")
            print(f"Compatibility: {score:.2f}%")
            print("-" * 35)

        # Allow the user to inspect a candidate by rank.
        # 순위를 입력하여 후보자의 상세 정보를 확인한다.
        while True:
            print("\nEnter a rank to view details.")
            print("0. Back to Matching Menu")

            choice = self.get_valid_input(
                "Select: ", 0, len(displayed)
            )

            if choice == 0:
                return

            candidate = displayed[choice - 1][0]
            self.show_details(candidate)

    # Get a valid integer within a specified range.
    # 지정된 범위 내의 올바른 정수를 입력받는다.
    def get_valid_input(self, prompt, minimum, maximum):
        while True:
            try:
                value = int(input(prompt))

                if minimum <= value <= maximum:
                    return value

                print(f"Please enter a number from {minimum} to {maximum}.")

            except ValueError:
                print("Invalid input. Please enter an integer.")
        
    # Collect and update the user's lifestyle preferences.
    # 사용자의 생활 습관을 입력받고 수정한다.
    def questionnaire(self):
        print("\n===== Lifestyle Questionnaire =====")

        for i, criterion in enumerate(CRITERIA, start=1):
            question, options = QUESTIONS[criterion]

            print(f"\nQ{i}. {question}")

            for j, option in enumerate(options, start=1):
                print(f"{j}. {option}")

            answer = self.get_valid_input("Your answer: ", 1, 5)

            # Update the current user's lifestyle score.
            # 현재 사용자의 생활 습관 점수를 수정한다.
            self.current_user[criterion] = answer

        print("\nQuestionnaire completed successfully!")

    # Allow the user to select three different priorities.
    # 사용자가 서로 다른 세 가지 우선순위를 선택하도록 한다.
    def set_priorities(self):
        print("\n===== Matching Priorities =====")
        print("Select your three most important criteria.")

        priorities = []

        for i, criterion in enumerate(CRITERIA, start=1):
            print(f"{i}. {LABELS[criterion]}")

        while len(priorities) < 3:

            choice = self.get_valid_input(
                f"Priority {len(priorities) + 1}: ", 1, 5
            )

            selected = CRITERIA[choice - 1]

            # Prevent duplicate priority selections.
            # 동일한 항목을 중복 선택하지 못하도록 한다.
            if selected in priorities:
                print("You have already selected this criterion.")
                continue

            priorities.append(selected)

        self.current_user["priority_top3"] = priorities

        print("\nYour priorities have been updated!")

        for i, criterion in enumerate(priorities, start=1):
            print(f"{i}. {LABELS[criterion]}")
    
    # Collect optional search filters from the user.
    # 사용자에게 선택적인 검색 조건을 입력받는다.
    def set_filters(self):
        print("\n===== Search Filters =====")
        print("Press Enter to skip any filter.\n")

        filters = {}

        # Get the preferred age range.
        # 원하는 나이 범위를 입력받는다.
        while True:
            try:
                min_age = input("Minimum age: ").strip()
                max_age = input("Maximum age: ").strip()

                min_age = int(min_age) if min_age else 0
                max_age = int(max_age) if max_age else 100

                if 0 <= min_age <= max_age <= 100:
                    filters["min_age"] = min_age
                    filters["max_age"] = max_age
                    break

                print("Invalid age range.")

            except ValueError:
                print("Please enter valid numbers.")

        filters["nationality"] = input("Nationality: ").strip()
        filters["major"] = input("Major: ").strip()
        filters["language"] = input("Language: ").strip()

        # Get the minimum compatibility score.
        # 최소 매칭 점수를 입력받는다.
        while True:
            try:
                score = input("Minimum compatibility (0-100): ").strip()
                score = float(score) if score else 0

                if 0 <= score <= 100:
                    filters["min_score"] = score
                    break

                print("Score must be between 0 and 100.")

            except ValueError:
                print("Please enter a valid number.")

        return filters

        # Display detailed compatibility information.
    # 후보자의 상세 정보와 항목별 적합도를 출력한다.
    def show_details(self, candidate):
        print("\n===== Roommate Details =====")

        print(f"Name: {candidate['name']}")
        print(f"Age: {candidate['age']}")
        print(f"Major: {candidate['major']}")
        print(f"Nationality: {candidate['nationality']}")
        print(f"Languages: {', '.join(candidate['languages'])}")
        print(f"Allergy: {candidate['allergy']}")

        print("\n===== Compatibility Analysis =====")

        my_score = self.calculate_score(
            self.current_user, candidate
        )

        other_score = self.calculate_score(
            candidate, self.current_user
        )

        print(f"Your Compatibility: {my_score:.2f}%")
        print(f"Candidate's Compatibility: {other_score:.2f}%")
        print(f"Mutual Compatibility: {self.mutual_score(candidate):.2f}%")

        strengths = []
        conflicts = []

        for criterion in CRITERIA:
            my_value = self.current_user[criterion]
            other_value = candidate[criterion]

            difference = abs(my_value - other_value)
            similarity = (1 - difference / 4) * 100

            print(f"{LABELS[criterion]}: {similarity:.0f}%")

            # Classify similarities and potential conflicts.
            # 잘 맞는 항목과 잠재적인 갈등 항목을 분류한다.
            if difference <= 1:
                strengths.append(LABELS[criterion])

            elif difference >= 3:
                conflicts.append(LABELS[criterion])

        # Find languages shared by both users.
        # 두 사용자가 공통으로 사용하는 언어를 찾는다.
        common_languages = (
            set(self.current_user["languages"])
            & set(candidate["languages"])
        )

        print("\n===== Matching Summary =====")

        print("Common Languages:",
              ", ".join(sorted(common_languages)) or "None")

        print("Strengths:",
              ", ".join(strengths) or "None")

        print("Potential Conflicts:",
              ", ".join(conflicts) or "None")

        answer = input("\nSend a roommate request? (y/n): ").strip().lower()
        if answer == "y":
            community.send_request(self.current_user, candidate)
    
    # Main menu for the roommate matching module.
    # 룸메이트 매칭 모듈의 메인 메뉴.
    def menu(self):

        while True:
            print("\n" + "=" * 40)
            print("      KU ROOMIE - ROOMMATE MATCHING")
            print("=" * 40)

            print("1. View My Lifestyle")
            print("2. Lifestyle Questionnaire")
            print("3. Set Matching Priorities")
            print("4. Recommend Roommates")
            print("5. View Full Ranking")
            print("6. Search with Filters")
            print("0. Back to Main Menu")

            choice = self.get_valid_input(
                "\nSelect an option: ", 0, 6
            )

            if choice == 1:
                self.show_lifestyle()

            elif choice == 2:
                self.questionnaire()

            elif choice == 3:
                self.set_priorities()

            elif choice == 4:
                top_n = self.get_valid_input(
                    "Number of recommendations (1-10): ",
                    1, 10
                )

                self.recommend(top_n)

            elif choice == 5:
                self.recommend(None)

            elif choice == 6:
                filters = self.set_filters()
                self.recommend(None, filters)

            elif choice == 0:
                print("Returning to main menu...")
                return
# Entry point for the roommate matching module.
# 다른 모듈에서 룸메이트 매칭 기능을 호출하는 진입 함수.
def matching_menu(current_user, users):
    matcher = RoommateMatcher(current_user, users)
    matcher.menu()

def roommate_matching(user):
    if community.get_status(user["student_id"]) == "matched":
        print("\nYou are already matched. Matching is closed for you.")
        return
    users = user_management.load_users()
    RoommateMatcher(user, users).menu()
    users = user_management.load_users()      
    for u in users:
        if u["student_id"] == user["student_id"]:
            u.update(user)
            break
    user_management.save_users(users)
