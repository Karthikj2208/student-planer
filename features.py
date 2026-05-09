# =============================================================================
# FILE: features.py
# OWNER: Teammate 3
# PURPOSE: This file contains helper functions that sit between the UI (main.py)
#          and the database (database.py). It handles things like calculating
#          statistics, getting unique subjects, checking if a task is overdue,
#          and formatting tasks nicely for display in the list.
# =============================================================================

from datetime import date  # Built-in Python module for working with dates


# -----------------------------------------------------------------------------
# get_stats(tasks)
# Takes a list of task tuples (from get_all_tasks() in database.py) and counts
# how many tasks are done, how many are pending, and the total.
# Returns a dictionary like: {"done": 3, "pending": 5, "total": 8}
# -----------------------------------------------------------------------------
def get_stats(tasks):
    # Start all counters at zero
    done_count = 0
    pending_count = 0

    # Loop through every task in the list
    for task in tasks:
        # task[5] is the is_done column (0 = pending, 1 = done)
        if task[5] == 1:
            done_count = done_count + 1
        else:
            pending_count = pending_count + 1

    # Build and return the stats dictionary
    stats = {
        "done": done_count,
        "pending": pending_count,
        "total": len(tasks)
    }

    return stats


# -----------------------------------------------------------------------------
# get_unique_subjects(tasks)
# Takes a list of task tuples and returns a sorted list of unique subject names.
# "All" is always added as the first item so it can be used as a filter option.
# Example return: ["All", "Chemistry", "Maths", "Physics"]
# -----------------------------------------------------------------------------
def get_unique_subjects(tasks):
    # Use a regular list to collect subjects we've seen already
    seen_subjects = []

    for task in tasks:
        # task[1] is the subject column
        subject = task[1]

        # Only add the subject if we haven't seen it before
        if subject not in seen_subjects:
            seen_subjects.append(subject)

    # Sort the subjects alphabetically so they're easy to read
    seen_subjects.sort()

    # Add "All" at the beginning as the default filter option
    seen_subjects.insert(0, "All")

    return seen_subjects


# -----------------------------------------------------------------------------
# is_overdue(deadline_str)
# Takes a deadline string in "YYYY-MM-DD" format and checks if that date has
# already passed. Returns True if overdue, False if not (or if invalid/empty).
# -----------------------------------------------------------------------------
def is_overdue(deadline_str):
    # If the deadline is empty or blank, it can't be overdue
    if not deadline_str or deadline_str.strip() == "":
        return False

    # Try to parse the deadline string into a real date object
    try:
        # Split the string into year, month, day parts
        parts = deadline_str.strip().split("-")

        # Make sure we have exactly 3 parts: year, month, day
        if len(parts) != 3:
            return False

        year  = int(parts[0])
        month = int(parts[1])
        day   = int(parts[2])

        # Create a date object from those parts
        deadline_date = date(year, month, day)

        # Compare to today's date
        today = date.today()

        # Return True if the deadline is before today
        return deadline_date < today

    except (ValueError, IndexError):
        # If parsing fails for any reason, treat it as not overdue
        return False


# -----------------------------------------------------------------------------
# format_task_display(task)
# Takes a single task tuple and returns a nicely formatted string for showing
# in the Listbox. The format is:
#   [DONE] Subject — Task Name | Due: YYYY-MM-DD | Priority: High
#   [    ] Subject — Task Name | Due: YYYY-MM-DD | Priority: Low  ⚠ OVERDUE
# An overdue warning is added if the task isn't done and the deadline passed.
# -----------------------------------------------------------------------------
def format_task_display(task):
    # Unpack all columns from the task tuple for readability
    task_id    = task[0]
    subject    = task[1]
    task_name  = task[2]
    deadline   = task[3]
    priority   = task[4]
    is_done    = task[5]

    # Choose the status label based on whether the task is done
    if is_done == 1:
        status_label = "[DONE]"
    else:
        status_label = "[    ]"

    # Build the main display string
    display = "{} {} — {} | Due: {} | Priority: {}".format(
        status_label,
        subject,
        task_name,
        deadline,
        priority
    )

    # Add an overdue warning if the task is not done and the deadline has passed
    if is_done == 0 and is_overdue(deadline):
        display = display + "  ⚠ OVERDUE"

    return display
