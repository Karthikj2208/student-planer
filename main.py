# =============================================================================
# FILE: main.py
# OWNER: Teammate 2
# PURPOSE: This is the entry point of the Student Study Planner app.
#          It builds the full Tkinter GUI window, connects the UI to the
#          database (database.py) and helper features (features.py), and
#          handles all user interactions like adding, filtering, and deleting
#          tasks. Run this file to start the app.
# =============================================================================

import tkinter as tk                  # Main GUI library (built into Python)
from tkinter import messagebox        # For pop-up dialog boxes
import database                       # Our database functions (Teammate 1's file)
import features                       # Our helper functions (Teammate 3's file)


# =============================================================================
# GLOBAL STATE
# We store the list of currently displayed tasks here so that "Mark as Done"
# and "Delete Task" can look up which task the user selected in the Listbox.
# =============================================================================
displayed_tasks = []   # Will hold the task tuples currently shown in the list


# =============================================================================
# ACTION FUNCTIONS
# These functions are called when the user clicks buttons.
# =============================================================================

# -----------------------------------------------------------------------------
# add_task_action()
# Reads the input fields, validates them, then adds the task to the database.
# Shows a success or error message in the status label.
# -----------------------------------------------------------------------------
def add_task_action():
    # Read the values from all input fields
    subject   = entry_subject.get().strip()
    task_name = entry_task_name.get().strip()
    deadline  = entry_deadline.get().strip()
    priority  = priority_var.get()

    # Basic validation — make sure nothing important is left empty
    if subject == "" or task_name == "" or deadline == "":
        label_status.config(text="Please fill in all fields.", fg="#e74c3c")
        return

    # Check that the deadline looks like YYYY-MM-DD (basic length check)
    if len(deadline) != 8 or deadline[2] != "-" or deadline[5] != "-":
        label_status.config(text="Deadline must be in DD-MM-YY format.", fg="#e74c3c")
        return

    # Add the task to the database using Teammate 1's function
    database.add_task(subject, task_name, deadline, priority)

    # Show a success message
    label_status.config(text="Task added successfully!", fg="#27ae60")

    # Clear the input fields so the user can add another task
    entry_subject.delete(0, tk.END)
    entry_task_name.delete(0, tk.END)
    entry_deadline.delete(0, tk.END)
    priority_var.set("High")

    # Refresh the task list and the subject filter dropdown
    refresh_task_list()
    refresh_subject_filter()


# -----------------------------------------------------------------------------
# refresh_task_list()
# Loads tasks from the database (using current filter settings), clears the
# Listbox, and re-populates it with formatted task strings.
# Also updates the stats label at the bottom.
# -----------------------------------------------------------------------------
def refresh_task_list():
    global displayed_tasks

    # Get the currently selected filter values
    subject_filter = subject_filter_var.get()
    status_filter  = status_filter_var.get()

    # Fetch the matching tasks from the database
    displayed_tasks = database.get_tasks_by_filter(subject_filter, status_filter)

    # Clear everything currently in the Listbox
    listbox_tasks.delete(0, tk.END)

    # Define colors for each priority level
    priority_colors = {
        "High":   "#e74c3c",   # Red for high priority
        "Medium": "#e67e22",   # Orange for medium priority
        "Low":    "#27ae60"    # Green for low priority
    }

    # Add each task to the Listbox with a formatted string and color
    for index, task in enumerate(displayed_tasks):
        # Use Teammate 3's format function to build the display string
        display_text = features.format_task_display(task)

        # Insert the text into the Listbox at the end
        listbox_tasks.insert(tk.END, display_text)

        # Color the entry based on the task's priority (task[4] is priority)
        task_priority = task[4]
        row_color = priority_colors.get(task_priority, "#ecf0f1")
        listbox_tasks.itemconfig(index, fg=row_color)

    # Update the stats label using all tasks (not just filtered ones)
    all_tasks = database.get_all_tasks()
    stats = features.get_stats(all_tasks)
    label_stats.config(
        text="{} done  |  {} pending  |  {} total".format(
            stats["done"], stats["pending"], stats["total"]
        )
    )


# -----------------------------------------------------------------------------
# refresh_subject_filter()
# Rebuilds the Subject filter dropdown to include all current unique subjects.
# Called after adding a task in case a new subject was entered.
# -----------------------------------------------------------------------------
def refresh_subject_filter():
    # Get all tasks to extract subject names from
    all_tasks = database.get_all_tasks()

    # Get unique subjects with "All" at the front (Teammate 3's function)
    unique_subjects = features.get_unique_subjects(all_tasks)

    # Rebuild the dropdown menu options
    menu = subject_filter_menu["menu"]
    menu.delete(0, tk.END)   # Remove all old options first

    for subject in unique_subjects:
        # We use a default argument trick so each option sets the right value
        menu.add_command(
            label=subject,
            command=tk._setit(subject_filter_var, subject)
        )

    # Make sure the current selection is still valid; reset to "All" if needed
    if subject_filter_var.get() not in unique_subjects:
        subject_filter_var.set("All")


# -----------------------------------------------------------------------------
# apply_filter_action()
# Called when the "Apply Filter" button is clicked.
# Just refreshes the list using whatever filters are currently selected.
# -----------------------------------------------------------------------------
def apply_filter_action():
    refresh_task_list()


# -----------------------------------------------------------------------------
# mark_done_action()
# Marks the task selected in the Listbox as done in the database.
# Shows an error if no task is selected.
# -----------------------------------------------------------------------------
def mark_done_action():
    # Get the index of the selected item in the Listbox
    selection = listbox_tasks.curselection()

    # If nothing is selected, warn the user
    if not selection:
        messagebox.showwarning("No Selection", "Please select a task to mark as done.")
        return

    # The selected index corresponds to the same position in displayed_tasks
    selected_index = selection[0]
    selected_task  = displayed_tasks[selected_index]

    # task[0] is the task's id in the database
    task_id = selected_task[0]

    # Mark it done using Teammate 1's function
    database.mark_task_done(task_id)

    # Refresh the list to show the updated status
    refresh_task_list()


# -----------------------------------------------------------------------------
# delete_task_action()
# Deletes the task selected in the Listbox from the database after confirmation.
# -----------------------------------------------------------------------------
def delete_task_action():
    # Get the index of the selected item
    selection = listbox_tasks.curselection()

    # If nothing is selected, warn the user
    if not selection:
        messagebox.showwarning("No Selection", "Please select a task to delete.")
        return

    # Ask the user to confirm before permanently deleting
    confirmed = messagebox.askyesno("Delete Task", "Are you sure you want to delete this task?")

    if confirmed:
        selected_index = selection[0]
        selected_task  = displayed_tasks[selected_index]
        task_id        = selected_task[0]

        # Delete using Teammate 1's function
        database.delete_task(task_id)

        # Refresh the list and the subject dropdown
        refresh_task_list()
        refresh_subject_filter()


# =============================================================================
# APP SETUP
# Create the database and initialize the main window.
# =============================================================================

# Make sure the database and table exist before doing anything else
database.create_database()

# Create the main Tkinter window
root = tk.Tk()
root.title("Student Study Planner")
root.geometry("900x620")
root.resizable(False, False)
root.configure(bg="#1e2a38")   # Dark navy background for the whole window


# =============================================================================
# LEFT PANEL — Add New Task
# This frame sits on the left side and contains all the input fields for
# adding a new task to the planner.
# =============================================================================

# Create the left panel frame
frame_left = tk.Frame(root, bg="#2c3e50", width=300, padx=20, pady=20)
frame_left.pack(side=tk.LEFT, fill=tk.Y, padx=(15, 8), pady=15)
frame_left.pack_propagate(False)   # Prevent the frame from shrinking

# --- Heading ---
label_heading_left = tk.Label(
    frame_left,
    text="Add New Task",
    font=("Courier", 16, "bold"),
    bg="#2c3e50",
    fg="#f0c040"
)
label_heading_left.pack(pady=(5, 20))

# --- Subject Field ---
label_subject = tk.Label(
    frame_left, text="Subject:", font=("Courier", 11),
    bg="#2c3e50", fg="#ecf0f1", anchor="w"
)
label_subject.pack(fill=tk.X)

entry_subject = tk.Entry(
    frame_left, font=("Courier", 11), bg="#34495e", fg="#ecf0f1",
    insertbackground="white", relief=tk.FLAT, bd=5
)
entry_subject.pack(fill=tk.X, pady=(2, 12))

# --- Task Name Field ---
label_task_name = tk.Label(
    frame_left, text="Task Name:", font=("Courier", 11),
    bg="#2c3e50", fg="#ecf0f1", anchor="w"
)
label_task_name.pack(fill=tk.X)

entry_task_name = tk.Entry(
    frame_left, font=("Courier", 11), bg="#34495e", fg="#ecf0f1",
    insertbackground="white", relief=tk.FLAT, bd=5
)
entry_task_name.pack(fill=tk.X, pady=(2, 12))

# --- Deadline Field ---
label_deadline = tk.Label(
    frame_left, text="Deadline (YYYY-MM-DD):", font=("Courier", 11),
    bg="#2c3e50", fg="#ecf0f1", anchor="w"
)
label_deadline.pack(fill=tk.X)

entry_deadline = tk.Entry(
    frame_left, font=("Courier", 11), bg="#34495e", fg="#ecf0f1",
    insertbackground="white", relief=tk.FLAT, bd=5
)
entry_deadline.insert(0, "YYYY-MM-DD")   # Placeholder hint text
entry_deadline.pack(fill=tk.X, pady=(2, 12))

# Clear the placeholder text when the user clicks on the deadline field
def clear_placeholder(event):
    if entry_deadline.get() == "YYYY-MM-DD":
        entry_deadline.delete(0, tk.END)

entry_deadline.bind("<FocusIn>", clear_placeholder)

# --- Priority Dropdown ---
label_priority = tk.Label(
    frame_left, text="Priority:", font=("Courier", 11),
    bg="#2c3e50", fg="#ecf0f1", anchor="w"
)
label_priority.pack(fill=tk.X)

priority_var = tk.StringVar(root)
priority_var.set("High")   # Default value

option_priority = tk.OptionMenu(frame_left, priority_var, "High", "Medium", "Low")
option_priority.config(
    font=("Courier", 11), bg="#34495e", fg="#ecf0f1",
    activebackground="#4a6278", activeforeground="white",
    relief=tk.FLAT, bd=0, highlightthickness=0
)
option_priority["menu"].config(bg="#34495e", fg="#ecf0f1", font=("Courier", 11))
option_priority.pack(fill=tk.X, pady=(2, 18))

# --- Add Task Button ---
button_add = tk.Button(
    frame_left,
    text="＋  Add Task",
    font=("Courier", 12, "bold"),
    bg="#f0c040",
    fg="#1e2a38",
    activebackground="#d4a800",
    relief=tk.FLAT,
    bd=0,
    padx=10,
    pady=8,
    command=add_task_action   # Calls our add function when clicked
)
button_add.pack(fill=tk.X, pady=(0, 12))

# --- Status Label ---
# This label shows success/error messages after adding a task
label_status = tk.Label(
    frame_left, text="", font=("Courier", 10),
    bg="#2c3e50", fg="#27ae60", wraplength=240
)
label_status.pack(fill=tk.X)


# =============================================================================
# RIGHT PANEL — View Tasks
# This frame sits on the right side and shows the task list with filters,
# a scrollable Listbox, action buttons, and a stats summary at the bottom.
# =============================================================================

# Create the right panel frame
frame_right = tk.Frame(root, bg="#2c3e50", padx=20, pady=20)
frame_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 15), pady=15)

# --- Heading ---
label_heading_right = tk.Label(
    frame_right,
    text="Your Tasks",
    font=("Courier", 16, "bold"),
    bg="#2c3e50",
    fg="#f0c040"
)
label_heading_right.pack(pady=(5, 15))

# --- Filter Row ---
# A small frame to hold the two filter dropdowns and the apply button side by side
frame_filters = tk.Frame(frame_right, bg="#2c3e50")
frame_filters.pack(fill=tk.X, pady=(0, 12))

# Subject filter dropdown
label_filter_subject = tk.Label(
    frame_filters, text="Subject:", font=("Courier", 10),
    bg="#2c3e50", fg="#bdc3c7"
)
label_filter_subject.pack(side=tk.LEFT, padx=(0, 4))

subject_filter_var = tk.StringVar(root)
subject_filter_var.set("All")

# We keep a reference to the menu widget so we can rebuild it later
subject_filter_menu = tk.OptionMenu(frame_filters, subject_filter_var, "All")
subject_filter_menu.config(
    font=("Courier", 10), bg="#34495e", fg="#ecf0f1",
    activebackground="#4a6278", relief=tk.FLAT, bd=0,
    highlightthickness=0, width=10
)
subject_filter_menu["menu"].config(bg="#34495e", fg="#ecf0f1", font=("Courier", 10))
subject_filter_menu.pack(side=tk.LEFT, padx=(0, 14))

# Status filter dropdown
label_filter_status = tk.Label(
    frame_filters, text="Status:", font=("Courier", 10),
    bg="#2c3e50", fg="#bdc3c7"
)
label_filter_status.pack(side=tk.LEFT, padx=(0, 4))

status_filter_var = tk.StringVar(root)
status_filter_var.set("All")

option_status_filter = tk.OptionMenu(frame_filters, status_filter_var, "All", "Pending", "Done")
option_status_filter.config(
    font=("Courier", 10), bg="#34495e", fg="#ecf0f1",
    activebackground="#4a6278", relief=tk.FLAT, bd=0,
    highlightthickness=0, width=8
)
option_status_filter["menu"].config(bg="#34495e", fg="#ecf0f1", font=("Courier", 10))
option_status_filter.pack(side=tk.LEFT, padx=(0, 14))

# Apply Filter button
button_filter = tk.Button(
    frame_filters,
    text="Apply Filter",
    font=("Courier", 10, "bold"),
    bg="#3498db",
    fg="white",
    activebackground="#2980b9",
    relief=tk.FLAT,
    bd=0,
    padx=10,
    pady=4,
    command=apply_filter_action
)
button_filter.pack(side=tk.LEFT)

# --- Task Listbox with Scrollbar ---
# A frame to hold both the listbox and its scrollbar together
frame_listbox = tk.Frame(frame_right, bg="#2c3e50")
frame_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

# The scrollbar on the right side of the listbox
scrollbar = tk.Scrollbar(frame_listbox, orient=tk.VERTICAL)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

# The Listbox that shows all the tasks
listbox_tasks = tk.Listbox(
    frame_listbox,
    font=("Courier", 11),
    bg="#1e2a38",
    fg="#ecf0f1",
    selectbackground="#f0c040",
    selectforeground="#1e2a38",
    activestyle="none",
    relief=tk.FLAT,
    bd=0,
    yscrollcommand=scrollbar.set   # Link to the scrollbar
)
listbox_tasks.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Link the scrollbar back to the listbox so they work together
scrollbar.config(command=listbox_tasks.yview)

# --- Action Buttons Row ---
frame_buttons = tk.Frame(frame_right, bg="#2c3e50")
frame_buttons.pack(fill=tk.X, pady=(0, 10))

# Mark as Done button
button_done = tk.Button(
    frame_buttons,
    text="✔  Mark as Done",
    font=("Courier", 11, "bold"),
    bg="#27ae60",
    fg="white",
    activebackground="#1e8449",
    relief=tk.FLAT,
    bd=0,
    padx=12,
    pady=7,
    command=mark_done_action
)
button_done.pack(side=tk.LEFT, padx=(0, 10))

# Delete Task button
button_delete = tk.Button(
    frame_buttons,
    text="✖  Delete Task",
    font=("Courier", 11, "bold"),
    bg="#e74c3c",
    fg="white",
    activebackground="#c0392b",
    relief=tk.FLAT,
    bd=0,
    padx=12,
    pady=7,
    command=delete_task_action
)
button_delete.pack(side=tk.LEFT)

# --- Stats Label ---
# Shows a summary of done vs pending tasks at the very bottom
label_stats = tk.Label(
    frame_right,
    text="0 done  |  0 pending  |  0 total",
    font=("Courier", 10),
    bg="#2c3e50",
    fg="#95a5a6"
)
label_stats.pack(anchor="w")


# =============================================================================
# INITIAL DATA LOAD
# Populate the task list and subject filter when the app first opens.
# =============================================================================

refresh_task_list()       # Load and display all tasks from the database
refresh_subject_filter()  # Populate the subject filter dropdown


# =============================================================================
# START THE APP
# root.mainloop() keeps the window open and listens for user interactions.
# This must always be the very last line.
# =============================================================================
root.mainloop()
