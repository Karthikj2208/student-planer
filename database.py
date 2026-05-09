# =============================================================================
# FILE: database.py
# OWNER: Teammate 1
# PURPOSE: This file handles everything related to the SQLite database.
#          It creates the database file (studyplanner.db), defines the tasks
#          table, and provides functions to add, retrieve, update, and delete
#          tasks. All other files import and use these functions.
# =============================================================================

import sqlite3  # Built-in Python library for working with SQLite databases


# The name of our database file. SQLite stores everything in one .db file.
DATABASE_FILE = "studyplanner.db"


# -----------------------------------------------------------------------------
# create_database()
# This function creates the database file and the 'tasks' table if they don't
# already exist. It's safe to call every time the app starts.
# -----------------------------------------------------------------------------
def create_database():
    # Connect to the database file (creates it if it doesn't exist)
    connection = sqlite3.connect(DATABASE_FILE)

    # A cursor lets us send SQL commands to the database
    cursor = connection.cursor()

    # Create the 'tasks' table with all required columns
    # "IF NOT EXISTS" means it won't crash if the table is already there
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            subject   TEXT,
            task_name TEXT,
            deadline  TEXT,
            priority  TEXT,
            is_done   INTEGER DEFAULT 0
        )
    """)

    # Save the changes and close the connection
    connection.commit()
    connection.close()


# -----------------------------------------------------------------------------
# add_task(subject, task_name, deadline, priority)
# Inserts a new task into the database.
# 'is_done' starts at 0 (not done) automatically.
# -----------------------------------------------------------------------------
def add_task(subject, task_name, deadline, priority):
    # Connect to the database
    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    # Insert a new row into the tasks table
    # We use ? placeholders to safely insert values (prevents SQL injection)
    cursor.execute("""
        INSERT INTO tasks (subject, task_name, deadline, priority, is_done)
        VALUES (?, ?, ?, ?, 0)
    """, (subject, task_name, deadline, priority))

    # Save the changes
    connection.commit()
    connection.close()


# -----------------------------------------------------------------------------
# get_all_tasks()
# Returns all tasks from the database as a list of tuples.
# Each tuple looks like: (id, subject, task_name, deadline, priority, is_done)
# -----------------------------------------------------------------------------
def get_all_tasks():
    # Connect to the database
    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    # Select every row from the tasks table
    cursor.execute("SELECT * FROM tasks")

    # fetchall() returns a list of all matching rows
    all_tasks = cursor.fetchall()

    connection.close()

    return all_tasks


# -----------------------------------------------------------------------------
# mark_task_done(task_id)
# Sets is_done = 1 for the task with the given id.
# This means the task is marked as completed.
# -----------------------------------------------------------------------------
def mark_task_done(task_id):
    # Connect to the database
    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    # Update only the row where the id matches
    cursor.execute("""
        UPDATE tasks SET is_done = 1 WHERE id = ?
    """, (task_id,))

    # Save the change
    connection.commit()
    connection.close()


# -----------------------------------------------------------------------------
# delete_task(task_id)
# Permanently removes a task from the database using its id.
# -----------------------------------------------------------------------------
def delete_task(task_id):
    # Connect to the database
    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    # Delete the row that matches the given task id
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    # Save the change
    connection.commit()
    connection.close()


# -----------------------------------------------------------------------------
# get_tasks_by_filter(subject_filter, status_filter)
# Returns tasks filtered by subject and/or completion status.
#   subject_filter → a subject name like "Maths", or "All" for every subject
#   status_filter  → "All", "Pending" (is_done=0), or "Done" (is_done=1)
# -----------------------------------------------------------------------------
def get_tasks_by_filter(subject_filter, status_filter):
    # Connect to the database
    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    # Start with a base query that gets everything
    query = "SELECT * FROM tasks WHERE 1=1"

    # We'll collect the filter values here to pass safely into the query
    params = []

    # If a specific subject is chosen, add a subject filter
    if subject_filter != "All":
        query = query + " AND subject = ?"
        params.append(subject_filter)

    # If "Pending" is chosen, only get tasks where is_done = 0
    if status_filter == "Pending":
        query = query + " AND is_done = 0"

    # If "Done" is chosen, only get tasks where is_done = 1
    elif status_filter == "Done":
        query = query + " AND is_done = 1"

    # Run the final query with any collected parameters
    cursor.execute(query, params)
    filtered_tasks = cursor.fetchall()

    connection.close()

    return filtered_tasks
