WIDTH = 60

def title(text):
    print(f"\n{'='*20} {text} {'='*20}\n")

def select(*options):
    if options:
        print()
        for option in options:
            print(option)
    choice = input("\nSelect: ").strip().lower()
    print()
    return choice
