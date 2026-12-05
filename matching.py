from ui import title, select
import community
import user_management

CRITERIA = [
    "sleep_schedule",
    "cleanliness",
    "noise_sensitivity",
    "study_habit",
    "temperature_pref"
]

LABELS = {
    "sleep_schedule": "Sleep Schedule",
    "cleanliness": "Cleanliness",
    "noise_sensitivity": "Noise Sensitivity",
    "study_habit": "Study Habit",
    "temperature_pref": "Temperature Preference"
}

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


    def __init__(self, current_user, users):
        self.current_user = current_user
        self.users = users


    def show_lifestyle(self):
        title("My Lifestyle")
        print("Name:", self.current_user["name"])

        for criterion in CRITERIA:
            print(
                LABELS[criterion],
                ":",
                self.current_user[criterion]
            )


    def get_weights(self, user):
        weights = {}


        for criterion in CRITERIA:
            weights[criterion] = 1

        priorities = user["priority_top3"]
        priority_weights = [3, 2, 1.5]


        for i in range(len(priorities)):
            weights[priorities[i]] = priority_weights[i]

        return weights
    

    def calculate_score(self, user, candidate):
        weights = self.get_weights(user)

        total_score = 0
        total_weight = 0

        for criterion in CRITERIA:
            difference = abs(user[criterion] - candidate[criterion])
            similarity = 1 - difference / 4


            total_score += similarity * weights[criterion]
            total_weight += weights[criterion]

        return total_score / total_weight * 100
    

    def mutual_score(self, candidate):
        my_score = self.calculate_score(
            self.current_user, candidate
        )

        candidate_score = self.calculate_score(
            candidate, self.current_user
        )

        return (my_score + candidate_score) / 2
    

    def filter_candidates(self, filters=None):

        if filters is None:
            filters = {}

        candidates = []

        for user in self.users:


            if user["student_id"] == self.current_user["student_id"]:
                continue


            if user["gender"] != self.current_user["gender"]:
                continue


            if user["age"] < filters.get("min_age", 0):
                continue

            if user["age"] > filters.get("max_age", 100):
                continue


            nationality = filters.get("nationality", "")

            if nationality:
                if user["nationality"].lower() != nationality.lower():
                    continue


            major = filters.get("major", "")

            if major:
                if major.lower() not in user["major"].lower():
                    continue

 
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


    def rank_candidates(self, filters=None):

        if filters is None:
            filters = {}

        candidates = self.filter_candidates(filters)
        results = []

        for candidate in candidates:
            score = self.mutual_score(candidate)


            if score < filters.get("min_score", 0):
                continue

            results.append((candidate, score))

        results.sort(key=lambda x: x[1], reverse=True)

        return results


    def recommend(self, top_n=5, filters=None):
        results = self.rank_candidates(filters)

        title("Recommended Roommates")
        print(f"Matching candidates: {len(results)}")

        if not results:
            print("No matching candidates found.")
            print("Try changing your search filters.")
            return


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


        while True:
            print("Enter a rank to view details.")
            choice = select("[x] Back")

            if choice == "x":
                return

            if choice.isdigit() and 1 <= int(choice) <= len(displayed):
                self.show_details(displayed[int(choice) - 1][0])
            else:
                print("Invalid input. Please try again.")
                

    def get_valid_input(self, prompt, minimum, maximum):
        while True:
            try:
                value = int(input(prompt))

                if minimum <= value <= maximum:
                    return value

                print(f"Please enter a number from {minimum} to {maximum}.")

            except ValueError:
                print("Invalid input. Please enter an integer.")
        

    def questionnaire(self):
        title("Lifestyle Questionnaire")

        for i, criterion in enumerate(CRITERIA, start=1):
            question, options = QUESTIONS[criterion]

            print(f"\nQ{i}. {question}\n")

            for j, option in enumerate(options, start=1):
                print(f"[{j}] {option}")
            answer = self.get_valid_input("\nSelect: ", 1, 5)
            

            self.current_user[criterion] = answer

        print("\nQuestionnaire completed successfully!")


    def set_priorities(self):
        title("Matching Priorities")
        print("Select your three most important criteria.")

        priorities = []

        for i, criterion in enumerate(CRITERIA, start=1):
            print(f"[{i}] {LABELS[criterion]}")

        while len(priorities) < 3:

            choice = self.get_valid_input(
                f"\nPriority {len(priorities) + 1}\nSelect: ", 1, 5
            )
            selected = CRITERIA[choice - 1]


            if selected in priorities:
                print("You have already selected this criterion.")
                continue

            priorities.append(selected)

        self.current_user["priority_top3"] = priorities

        print("\nYour priorities have been updated!")

        for i, criterion in enumerate(priorities, start=1):
            print(f"{i}. {LABELS[criterion]}")
    

    def set_filters(self):
        title("Search Filters")
        print("Press Enter to skip any filter.\n")

        filters = {}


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


    def show_details(self, candidate):
        title("Roommate Details")

        print(f"Name: {candidate['name']}")
        print(f"Age: {candidate['age']}")
        print(f"Major: {candidate['major']}")
        print(f"Nationality: {candidate['nationality']}")
        print(f"Languages: {', '.join(candidate['languages'])}")
        print(f"Allergy: {candidate['allergy']}")

        title("Compatibility Analysis")
        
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


            if difference <= 1:
                strengths.append(LABELS[criterion])

            elif difference >= 3:
                conflicts.append(LABELS[criterion])


        common_languages = (
            set(self.current_user["languages"])
            & set(candidate["languages"])
        )

        title("Matching Summary")

        print("Common Languages:",
              ", ".join(sorted(common_languages)) or "None")

        print("Strengths:",
              ", ".join(strengths) or "None")

        print("Potential Conflicts:",
              ", ".join(conflicts) or "None")

        print("\nSend a roommate request?")
        answer = select("[y] Yes", "[n] No")
        if answer == "y":
            community.send_request(self.current_user, candidate)
    

    def menu(self):

        while True:
            title("Roommate Matching")
            choice = select("[1] View My Lifestyle", "[2] Lifestyle Questionnaire", "[3] Set Matching Priorities", "[4] Recommend Roommates", "[5] View Full Ranking", "[6] Search with Filters", "[x] Back")

            if choice == "1":
                self.show_lifestyle()

            elif choice == "2":
                self.questionnaire()

            elif choice == "3":
                self.set_priorities()

            elif choice == "4":
                top_n = self.get_valid_input(
                    "\nNumber of recommendations (1-10)\nSelect: ", 1, 10
                )

                self.recommend(top_n)

            elif choice == "5":
                self.recommend(None)

            elif choice == "6":
                filters = self.set_filters()
                self.recommend(None, filters)

            elif choice == "x":
                print("Returning to main menu...")
                return
                
            else:
                print("Invalid input. Please try again.")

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

def compatibility(user_a, user_b):
    return RoommateMatcher(user_a, []).mutual_score(user_b)
