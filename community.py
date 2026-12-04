# 4. Notifications (accept/ reject)

def list_requests(uid):
  requests = _load_data(REQUESTS)
  pending = [r for r in requests if r["status"] == "pending" and r["to"] == uid]

  print(f"\n{'='*20} Received Request {'='*20}")
  for i, r in enumerate(pending, 1):
    sender = _get_user(r["from"])
      if sender is None:
        continue
    print(f"\n[{i}] Request from {sender['name']}")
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

    mode = input("\n[a] accept mode\t[r] reject mode\t [x] exit\n")
    if mode == "a":
      choice = input("\n[Enter the request number] accept [x] exit\n")
      if choice == "x":
        continue
      elif choice.isdigit() and 1 <= int(choice) <= len(pending):
        accept_request(pending[int(choice)-1])
        return
      else:
        print("Invalid input. Please try again.")

    elif mode == "r":
      choice = input("\n[Enter the request number] reject [a] reject all [x] exit\n")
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
    choice = input("\n[>] check\t[x] ignore\n")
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
    print("\nNo pending roomate requests.")
    return
  respond_requests(uid, pending)
  return
