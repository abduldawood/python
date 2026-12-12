# main.py
# Event Import from CSV  -  menu of the program.
# Run this file:  python main.py

import importer

SOURCE_FILE = "event.csv"
IMPORTED_FILE = "imported_events.csv"
SKIPPED_FILE = "skipped_lines.txt"

# we keep the results here so every menu option can use them
good_events = []
bad_lines = []
imported_once = False


def do_import():
    """Feature 1 and 2: read the csv and check every line."""
    global good_events, bad_lines, imported_once

    name = input("File name (press Enter for " + SOURCE_FILE + "): ").strip()
    if name == "":
        name = SOURCE_FILE

    try:
        good_events, bad_lines = importer.import_events(name)
        importer.save_events(good_events, IMPORTED_FILE)
        importer.save_skipped(bad_lines, SKIPPED_FILE)
        imported_once = True
        print("Import finished.")
        show_counts()
    except (FileNotFoundError, PermissionError, ValueError) as error:
        print("Could not import:", error)
    except Exception as error:
        # last safety net so the program never crashes
        print("Something went wrong:", error)


def show_skipped():
    """Feature 3: show skipped lines with the reason."""
    if not imported_once:
        print("Please import the file first (option 1).")
        return
    if len(bad_lines) == 0:
        print("No lines were skipped. All lines were good.")
        return
    print("\nSkipped lines")
    print("-" * 50)
    for line_no, text, reason in bad_lines:
        print("Line", line_no, "->", reason)
        print("   ", text)


def show_counts():
    """Feature 4: imported and skipped counts."""
    if not imported_once:
        print("Please import the file first (option 1).")
        return
    total = len(good_events) + len(bad_lines)
    print("\nLines checked :", total)
    print("Imported      :", len(good_events))
    print("Skipped       :", len(bad_lines))


def show_events():
    """Shows the events that were imported."""
    if not imported_once:
        print("Please import the file first (option 1).")
        return
    if len(good_events) == 0:
        print("No events were imported.")
        return
    print("\n%-4s %-18s %-13s %-11s %-6s %-5s %-5s %-4s" %
          ("ID", "Event", "Venue", "Date", "Time", "Team", "Fee", "Cap"))
    print("-" * 72)
    for e in good_events:
        print("%-4s %-18s %-13s %-11s %-6s %-5s %-5s %-4s" % tuple(e))


def menu():
    print("\n===== Event Import from CSV =====")
    print("1. Import events from CSV")
    print("2. Show imported events")
    print("3. Show skipped lines with reasons")
    print("4. Show imported / skipped counts")
    print("5. Exit")


while True:
    menu()
    choice = input("Enter your choice (1-5): ").strip()

    if choice == "1":
        do_import()
    elif choice == "2":
        show_events()
    elif choice == "3":
        show_skipped()
    elif choice == "4":
        show_counts()
    elif choice == "5":
        print("Thank you. Bye!")
        break
    else:
        print("Wrong choice. Please type a number from 1 to 5.")
