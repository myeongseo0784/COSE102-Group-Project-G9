# -*- coding: utf-8 -*-
"""dorm_info
Evelyn
1. KU dormitory rules and guidelines
2. Washing machine information
3. Cooking area information
4. Dormitory facility information
5. Search
6. Cookies
"""

from ui import title, select
import json, webbrowser
from pathlib import Path

DATA = Path(__file__).parent / "data"
FILE_NAMES = ["dorm.json", "guidelines.json", "kitchen.json", "wash.json"]
data = {}
cookies = {}

def load_info():
    for name in FILE_NAMES:
        try:
            with open(DATA / name, encoding="utf-8") as f:
                data[name] = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Cannot load info file {name}: {e}")


def show_rules():
    files = {
        "2": "guidelines.json",
        "3": "kitchen.json",
        "4": "wash.json"
    }
    while True:
        title("Select Information")
        choice = select(
            "[1] Dorm facilities",
            "[2] Dorm rules",
            "[3] Kitchen information",
            "[4] Laundry information",
            "[5] Show all",
            "[x] Back"
        )
        if choice == "x":
            return
        elif choice == "1":
            dorm_data = data.get("dorm.json", {})
            dormitories = dorm_data.get("dormitories", [])
            while True:
                title("Select Dormitory")
                options = [
                    f"[{i}] {dorm.get('name', 'Unknown Dormitory')}"
                    for i, dorm in enumerate(dormitories, 1)
                ]
                options.append("[x] Back")
                dorm_choice = select(*options)
                if dorm_choice == "x":
                    break
                if dorm_choice.isdigit():
                    index = int(dorm_choice) - 1
                    if 0 <= index < len(dormitories):
                        selected_dorm = dormitories[index]
                        title(selected_dorm.get("name", "Dormitory"))
                        display_data(selected_dorm)
                    else:
                        print("Invalid choice.")
                else:
                    print("Invalid choice.")
        elif choice == "5":
            selected_data = data.items()
        elif choice in files:
            filename = files[choice]
            if filename in data:
                selected_data = [(filename, data[filename])]
            else:
                print("Information not found:", filename)
                continue
        else:
            print("Invalid choice. Please try again.")
            continue
        if choice == "5" or choice in files:
            for name, content in selected_data:
                print("\n" + "=" * 60)
                title(Path(name).stem.upper())
                display_data(content)

def display_data(content, level=0):
    indent = "    " * level

    if isinstance(content, dict):
        for key, value in content.items():
            label = key.replace("_", " ").title()
            if isinstance(value, (dict, list)):
                print(f"\n{indent}--- {label} ---")
                display_data(value, level + 1)
            else:
                print(f"{indent}• {label}: {value}")
    elif isinstance(content, list):
        for i, item in enumerate(content, 1):
            if isinstance(item, (dict, list)):
                print(f"\n{indent}[{i}]")
                display_data(item, level + 1)
            else:
                print(f"{indent}• {item}")
    else:
        print(f"{indent}• {content}")

def search(keyword):
    keyword = keyword.strip().lower() 
    if not keyword:
        print("Please type a keyword.")
        return
        
    found = 0
    for name, content in data.items():
        text = json.dumps(content, ensure_ascii=False, indent=4)
        if keyword in text.lower():
            print(f"\nFound in: {name}")           
            for line in text.splitlines():
                if keyword.lower() in line.lower():
                    print(name, "->", line.strip())
                    found += 1
    if found == 0:
        print("Cannot find:", keyword)
    else:
        print(f"\nTotal results: {found}")

consent = "no"   # 묻기 전 기본값은 미동의

def ask_consent():
    global consent
    print("Do you agree to allow us to collect data?")
    while True:
        choice = select("[y] Yes", "[n] No")
        if choice in ("y", "n"):
            consent = "yes" if choice == "y" else "no"
            return
        print("Invalid input. Please try again.")

def cookie(key=None, value=None):
    if key is None:
        print(cookies)
    elif value is None:
        return cookies.get(key)
    elif consent.lower() == "yes":
        cookies[key] = value
        print("The collection of data is permitted.")
    else: 
        print("The collection of data is not permitted. Data cannot be collected.")

from urllib.parse import quote_plus

def show_map():
    dormitories = [
        "Student Dormitory",
        "Frontier Dormitory",
        "CJ I-House Dormitory",
        "Anam I-House Dormitory",
        "Global House Dormitory"
    ]
    title("Dormitory Locations")
    for i, dorm in enumerate(dormitories, 1):
        print(f"[{i}] {dorm}")
    choice = input("Choose a dormitory: ").strip()
    if choice in ["1", "2", "3", "4", "5"]:
        location = dormitories[int(choice) - 1]
        url = "https://www.google.com/maps/search/?api=1&query=" + quote_plus(
            "Korea University " + location
        )
        print(f"\nOpening map: {location}")
        webbrowser.open(url)
        print("If Google Maps does not open, use this link:")
        print(url)
    else:
        print("Invalid choice.")

def dorm_menu():
    if not data:
        load_info()
    while True:
        title("Dorm Information")
        choice = select("[1] Dorm Rules", "[2] Search", "[3] Dormitory location map", "[x] Back")
        if choice == "1":
            show_rules()
        elif choice == "2":
            search(input("Keyword: "))
        elif choice == "3":
            show_map()
        elif choice == "x":
            return
        else:
            print("Invalid input. Please try again.")
