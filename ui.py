WIDTH = 60

def title(text):
    print(f"\n{'='*WIDTH}")
    print(text.center(WIDTH))
    print(f"{'='*WIDTH}\n")

def select(*options):
    if options:
        print()
        for option in options:
            print(option)
    choice = input("\nSelect: ").strip().lower()
    print()
    return choice
