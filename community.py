"""
Community and Communication Module
- Notice board
- Matching status
- Roommate request
- Notifications (accept/ reject)
"""

from ui import title, select
import matching

import json
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).parent / "data"
POSTS = DATA / "posts.json"
REQUESTS = DATA / "requests.json"
USERS = DATA / "users.json"

def _load_data(path):
  try:
    with open(path, "r", encoding="utf-8") as f:
      return json.load(f)
  except FileNotFoundError:
    return []

def _save_data(path, data):
  with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)

def _get_time():
  return str(datetime.now())[:16]

def _get_user(uid):
  for s in _load_data(USERS):
    if uid == s["student_id"]:
      return s

# 1. Notice board
PAGE = 5

def _show_posts(posts, page, total):
  title(f"Notice Board ({page}/{total})")
  for i in range(0, PAGE):
    if ((page-1)*PAGE+i)<len(posts):
      p = posts[(page-1)*PAGE+i]
      print(f"[{p['post_id']}] {p['date']}  |  {p['category']}")
      print(f"    {p['title']}")
      print(f"    {p['url']}")

def notice_board():
  posts = _load_data(POSTS)
  posts.sort(key=lambda p: p["date"], reverse=True)
  if not posts:
    return

  page = 1
  while True:
    total = (len(posts) + PAGE - 1) // PAGE
    _show_posts(posts, page, total)
    while True:
      choice = select("[n] Next", "[p] Previous", "[x] Back")
      if choice == "n":
        if page < total:
          page += 1
          break
        else:
          print("This is the last page.")
      elif choice == "p":
        if page > 1:
          page -= 1
          break
        else:
          print("This is the first page")
      elif choice == "x":
        return
      else:
        print("Invalid input. Please try again.")
# 2. Matching status

def get_status(uid):
  for r in _load_data(REQUESTS):
    if r["status"] == "accepted" and uid in (r["from"], r["to"]):
      return "matched"
  return "available"

def count_pending(uid):
  count = 0
  for r in _load_data(REQUESTS):
    if r["status"] == "pending" and uid == r["to"]:
      count += 1
  return count

# 3. Roomate request

def send_request(user, target):
  my_id = user["student_id"]
  tar_id = target["student_id"]

  if get_status(my_id) == "matched":
    print("You are already matched.")
    return
  if get_status(tar_id) == "matched":
    print(f"{target['name']} is already matched.")
    return

  requests = _load_data(REQUESTS)

  for r in requests:
    if r["status"] == "pending" and my_id in (r["from"], r["to"]) and tar_id in (r["from"], r["to"]):
      print(f"A pending request with {target['name']} already exists.")
      return

  req_id = max([r["request_id"] for r in requests], default=0) + 1
  requests.append({"request_id": req_id, "from": my_id, "to": tar_id, "status": "pending", "when": _get_time()})
  _save_data(REQUESTS, requests)
  print(f"Request sent to {target['name']}.")

# 4. Notifications (accept/ reject)

def list_requests(uid):
  me = _get_user(uid)
  requests = _load_data(REQUESTS)
  pending = [r for r in requests if r["status"] == "pending" and r["to"] == uid]

  title("Received Requests")
  for i, r in enumerate(pending, 1):
    sender = _get_user(r["from"])
    if sender is None:
      continue
    score = matching.compatibility(me, sender)
    print(f"\n[{i}] Request from {sender['name']} (Compatibility: {score:.1f}%)\n")
    for k, v in sender.items():
      if k in ("student_id", "password", "name"):
        continue
      if k in ("languages", "priority_top3"):
        v = ", ".join(v)
      print(f"\t{k} : {v}")
  return pending

def respond_requests(uid, pending):
  while True:
    if not pending:
      print("No pending requests.")
      return

    mode = select("[a] Accept", "[r] Reject", "[x] Back")
    if mode == "a":
      print("Enter the request number to accept.")
      choice = select("[x] Back")
      if choice == "x":
        continue
      elif choice.isdigit() and 1 <= int(choice) <= len(pending):
        accept_request(pending[int(choice)-1])
        return
      else:
        print("Invalid input. Please try again.")

    elif mode == "r":
      print("Enter the request number to reject.")
      choice = select("[a] Reject All", "[x] Back")
      if choice == "x":
        continue
      elif choice == "a":
        for r in pending:
          reject_request(r)
        return
      elif choice.isdigit() and 1 <= int(choice) <= len(pending):
        reject_request(pending[int(choice)-1])
        pending = list_requests(uid)
      else:
        print("Invalid input. Please try again.")

    elif mode == "x":
      return
    else:
      print("Invalid input. Please try again.")

def accept_request(r):
  requests = _load_data(REQUESTS)
  pair = (r["from"], r["to"])
  for other in requests:
    if other["request_id"] == r["request_id"]:
      other["status"] = "accepted"
    elif other["status"] == "pending" and (other["from"] in pair or other["to"] in pair):
      other["status"] = "cancelled"
  _save_data(REQUESTS, requests)
  sender = _get_user(r['from'])
  if sender is None:
    return
  print(f"\nRequest from {sender['name']} accepted.")

def reject_request(r):
  requests = _load_data(REQUESTS)
  for other in requests:
    if other["request_id"] == r["request_id"]:
      other["status"] = "rejected"
  _save_data(REQUESTS, requests)
  sender = _get_user(r['from'])
  if sender is None:
    return
  print(f"\nRequest from {sender['name']} rejected.")

def cancel_requests(uid):
  requests = _load_data(REQUESTS)
  for r in requests:
    if r["status"] in ("pending", "accepted") and uid in (r["from"], r["to"]):
      r["status"] = "cancelled"
  _save_data(REQUESTS, requests)

def notification(uid):
  n = count_pending(uid)
  if n == 0:
    return
  if n == 1:
    print("You have a new roommate request.")
  elif n > 1:
    print(f"You have {n} new roommate requests.")

  while True:
    choice = select("[>] Check", "[x] Ignore")
    if choice == '>':
      pending = list_requests(uid)
      respond_requests(uid, pending)
      return
    elif choice == 'x':
      return
    else:
      print("Invalid input. Please try again.")

def received_request(uid):
  pending = list_requests(uid)
  if not pending:
    print("No pending requests.")
    return
  respond_requests(uid, pending)
  return
