import sqlite3
import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# =====================================================================
# 1. DATABASE BACKEND MANAGEMENT (Creates: school_library.db)
# =====================================================================
DB_NAME = "school_library.db"

def initialize_library_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Create a table to keep track of issued books
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS book_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_title TEXT NOT NULL,
            author_name TEXT NOT NULL,
            student_name TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# =====================================================================
# 2. TKINTER GRAPHICAL USER INTERFACE (GUI)
# =====================================================================
class LibraryTrackerApp:
    def __init__(self, root_window):
        self.root_window = root_window
        self.root_window.title("Digital School Library Book Tracker")
        self.root_window.geometry("750x500")
        
        # --- TOP SECTION: Input Registration Panel ---
        self.frame_form = ttk.LabelFrame(root_window, text=" Issue a New Book ", padding=15)
        self.frame_form.pack(padx=15, pady=15, fill="x")
        
        ttk.Label(self.frame_form, text="Book Title:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.input_title = ttk.Entry(self.frame_form, width=22)
        self.input_title.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(self.frame_form, text="Author:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.input_author = ttk.Entry(self.frame_form, width=20)
        self.input_author.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(self.frame_form, text="Student Name:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.input_student = ttk.Entry(self.frame_form, width=22)
        self.input_student.grid(row=1, column=1, padx=5, pady=5)
        
        self.btn_issue = ttk.Button(self.frame_form, text="Issue Book", command=self.issue_book)
        self.btn_issue.grid(row=1, column=3, padx=5, pady=5, sticky="e")
        
        # --- BOTTOM SECTION: Live Tracking Grid & Actions ---
        self.frame_grid = ttk.LabelFrame(root_window, text=" Library Distribution Inventory ", padding=10)
        self.frame_grid.pack(padx=15, pady=5, fill="both", expand=True)
        
        # Defining the Data Grid Columns
        self.tree = ttk.Treeview(self.frame_grid, columns=("ID", "Title", "Author", "Student", "Date", "Status"), show="headings")
        self.tree.heading("ID", text="Log ID")
        self.tree.heading("Title", text="Book Title")
        self.tree.heading("Author", text="Author Name")
        self.tree.heading("Student", text="Issued To")
        self.tree.heading("Date", text="Issue Date")
        self.tree.heading("Status", text="Status")
        
        # Layout Sizing for columns
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Title", width=160)
        self.tree.column("Author", width=120)
        self.tree.column("Student", width=130)
        self.tree.column("Date", width=100, anchor="center")
        self.tree.column("Status", width=90, anchor="center")
        
        self.tree.pack(fill="both", expand=True, pady=5)
        
        # Quick Action Management Row below the list
        self.frame_actions = ttk.Frame(self.frame_grid)
        self.frame_actions.pack(fill="x", pady=5)
        
        self.btn_return = ttk.Button(self.frame_actions, text="Mark Selected Book as Returned", command=self.return_book)
        self.btn_return.pack(side="right", padx=5)
        
        # Populate the table view with any saved database data upon opening
        self.refresh_inventory_table()

    # =====================================================================
    # 3. CONTROLLER ACTIONS & DATABASE OPERATIONS
    # =====================================================================
    def issue_book(self):
        title = self.input_title.get().strip()
        author = self.input_author.get().strip()
        student = self.input_student.get().strip()
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        default_status = "Borrowed"
        
        # Simple data screening rule
        if not title or not author or not student:
            messagebox.showwarning("Missing Fields", "Please populate Title, Author, and Student names to process.")
            return
            
        # SQL Insert Command Execution
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO book_logs (book_title, author_name, student_name, issue_date, status) VALUES (?, ?, ?, ?, ?)",
            (title, author, student, today_str, default_status)
        )
        conn.commit()
        conn.close()
        
        # Clean text entries out of form cells for convenience
        self.input_title.delete(0, tk.END)
        self.input_author.delete(0, tk.END)
        self.input_student.delete(0, tk.END)
        
        # Refresh visual data matching database tables
        self.refresh_inventory_table()
        messagebox.showinfo("Success", f"Book '{title}' successfully issued to {student}.")

    def return_book(self):
        # Read focus pointer matching what row a user clicked
        selected_item = self.tree.selection()
        
        if not selected_item:
            messagebox.showwarning("No Selection", "Please click on an active row from the list below to update its status.")
            return
            
        # Extract individual tuple data values out of clicked row
        row_values = self.tree.item(selected_item, "values")
        record_id = row_values[0]  # First column is our Primary Key ID
        
        # SQL Update Command execution
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("UPDATE book_logs SET status = 'Returned' WHERE id = ?", (record_id,))
        conn.commit()
        conn.close()
        
        # Sync changes live on screen viewport
        self.refresh_inventory_table()
        messagebox.showinfo("Status Updated", "The book record has been marked as Returned.")

    def refresh_inventory_table(self):
        # Wipe structural tree elements on screen before redrawing
        for entry in self.tree.get_children():
            self.tree.delete(entry)
            
        # Select current layout elements out of sqlite storage file
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM book_logs ORDER BY id DESC")
        database_rows = cursor.fetchall()
        conn.close()
        
        # Redraw rows using freshly extracted values
        for data in database_rows:
            self.tree.insert("", tk.END, values=data)

# =====================================================================
# 4. ENGINE RUNTIME EXECUTION BOOTSTRAPPER
# =====================================================================
if __name__ == "__main__":
    initialize_library_db()  # Verify structural DB file existence schema rules
    main_window = tk.Tk()
    app = LibraryTrackerApp(main_window)
    main_window.mainloop()