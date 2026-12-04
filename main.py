"""
KU Roomie
Contects the four modules:
  user_management.py  (Suho)        sign up / login / profile
  matching.py         (Youngseong)  questionnaire / recommendation
  community.py        (Myeongseo)   notice board / roommate requests
  dorm_info.py        (Dang Hong)   dorm information / rules / search
"""

import community
import matching
import user_management
import dorm_info

def header(user):
  uid = user["student_id"]
  print(f"KU Roomie | {user['name']} {uid} | New Requests {community.count_pending(uid)}\n")

def start():
  print(f"{'='*20} Welcome to KU Roomie {'='*20}")

  while True:
    choice = input("\n[1] login\t[2] sign up\t[x] exit\n")

    if choice == "1":
      user = user_management.login()
      if user is not None:
        return user
      else:
        print("Wrong ID or Password. Please try again.")

    elif choice == "2":
      user = user_management.signup()
      if user is not None:
        return user
      else:
        print("Please try again.")

    elif choice == "x":
      return None
    else:
      print("Invalid input. Please try again.")

def run_session(user):
  uid = user["student_id"]
  community.notification(uid)

  while True:
    print(f"{'='*60}")
    header(user)
    print("""[1] Roommate Matching
[2] Received Requests
[3] Notice Board
[4] Dorm Information
[5] My Profile
[6] Logout
[x] exit""")
    choice = input()

    if choice == "1":
      matching.roommate_matching(user)
    elif choice == "2":
      community.received_request(uid)
    elif choice == "3":
      community.notice_board()
    elif choice == "4":
      dorm_info.dorm_menu()
    elif choice == "5":
      user = user_management.profile_menu(user)
      if user is None:
          community.cancel_requests(uid)
          print("You have been logged out.")
          return 1
    elif choice == "6":
      print("Logged out.")
      return 1
    elif choice == "x":
      return 0
    else:
      print("Invalid input. Please try again.")

def main():
  while True:
    user = start()
    if user is None:
      break
    if not run_session(user):
      break
  print("Closed KU Roomie.")

if __name__ == "__main__":
  main()
