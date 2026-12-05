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
import json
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
    for name, content in data.items():
        title(f"{Path(name).stem.upper()}")
        if not isinstance(content, dict):
            content = {"info": content}
    
        for category, details in content.items():
            print(f"\n[{category.upper()}]\n")
            
            if isinstance(details, dict):
                for key, value in details.items():
                    print(f"- {key}: {value}")
            elif isinstance(details, list):
                for item in details:
                    print(f"- {item}")
            else:
                print(f"- {details}")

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

from IPython.display import display, HTML
def show_map():
    dormitories = [
        "Student Dormitory",
        "Frontier Dormitory",
        "CJ I-House Dormitory",
        "Anam I-House Dormitory",
        "Global House Dormitory",
    ]

    title("Dormitory Locations")
    for i, dorm in enumerate(dormitories, 1):
        print(f"[{i}] {dorm}")
    choice = input("Choose a dormitory: ").lower()
    if choice in ["1", "2", "3", "4", "5"]:
        location = dormitories[int(choice) - 1]
    else:
        print("Invalid choice.")
        return
    url = "https://www.google.com/maps/search/" + location.replace(" ", "+")
    display(HTML(f'''
    <a href="{url}" target="_blank" style="
        display: inline-block;
        background-color: #8C0000;
        color: white;
        padding: 12px 25px;
        text-decoration: none;
        border-radius: 6px;
        font-weight: bold;
        font-size: 15px;
    ">Go to Map</a> '''))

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
