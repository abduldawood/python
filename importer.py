# importer.py
# This file does the real work of the project:
# it reads the CSV file, checks every line and keeps the good and bad lines apart.

import csv
from datetime import datetime

# the columns we expect in the file, in this order
COLUMNS = ["event_id", "event_name", "venue", "date", "time",
           "team_size", "fee", "capacity"]


def check_line(row, seen_ids):
    """Checks one line. If something is wrong it raises ValueError
    with the reason. If everything is fine it returns a clean event."""

    # every line must have exactly 8 values
    if len(row) != len(COLUMNS):
        raise ValueError("expected 8 values but found " + str(len(row)))

    # remove extra spaces from all the values
    row = [value.strip() for value in row]
    event_id, name, venue, date, time, team_size, fee, capacity = row

    # text fields must not be empty
    if event_id == "" or name == "" or venue == "":
        raise ValueError("event id, name or venue is empty")

    # the same event id cannot come twice
    if event_id in seen_ids:
        raise ValueError("event id " + event_id + " is repeated")

    # date should look like 2026-12-20
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("date '" + date + "' is not valid (use YYYY-MM-DD)")

    # time should look like 10:00
    try:
        datetime.strptime(time, "%H:%M")
    except ValueError:
        raise ValueError("time '" + time + "' is not valid (use HH:MM)")

    # team size, fee and capacity must be numbers
    try:
        team_size = int(team_size)
    except ValueError:
        raise ValueError("team size '" + team_size + "' is not a number")

    try:
        fee = int(fee)
    except ValueError:
        raise ValueError("fee '" + fee + "' is not a number")

    try:
        capacity = int(capacity)
    except ValueError:
        raise ValueError("capacity '" + capacity + "' is not a number")

    # numbers must make sense
    if team_size < 1:
        raise ValueError("team size must be at least 1")
    if fee < 0:
        raise ValueError("fee cannot be negative")
    if capacity < 1:
        raise ValueError("capacity must be at least 1")

    return [event_id, name, venue, date, time, team_size, fee, capacity]


def import_events(filename):
    """Reads the whole file. Returns two lists:
    good  -> the events that passed all checks
    bad   -> (line number, original line, reason) for the lines we skipped
    One bad line never stops the import."""

    good = []
    bad = []
    seen_ids = []

    # these errors stop us only before we start reading lines
    try:
        file = open(filename, "r", newline="", encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError("file '" + filename + "' was not found")
    except PermissionError:
        raise PermissionError("no permission to open '" + filename + "'")

    with file:
        reader = csv.reader(file)

        # first line is the heading
        try:
            heading = next(reader)
        except StopIteration:
            raise ValueError("the file is empty")

        if [h.strip().lower() for h in heading] != COLUMNS:
            raise ValueError("the heading line is wrong. It should be: "
                             + ",".join(COLUMNS))

        line_no = 1
        while True:
            line_no = line_no + 1
            try:
                row = next(reader)
            except StopIteration:
                break
            except csv.Error as error:
                bad.append((line_no, "(unreadable line)", str(error)))
                continue

            # skip blank lines quietly
            if len(row) == 0:
                continue

            try:
                event = check_line(row, seen_ids)
                good.append(event)
                seen_ids.append(event[0])
            except ValueError as error:
                bad.append((line_no, ",".join(row), str(error)))

    return good, bad


def save_events(good, filename):
    """Saves the imported events to a new csv file."""
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        writer.writerows(good)


def save_skipped(bad, filename):
    """Saves the skipped lines and their reasons to a text file."""
    with open(filename, "w", encoding="utf-8") as file:
        for line_no, text, reason in bad:
            file.write("Line " + str(line_no) + ": " + reason + "\n")
            file.write("    " + text + "\n")
