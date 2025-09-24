import tkinter as tk
from tkinter import messagebox
import sqlite3
import datetime

# -------------------
# Database Setup
# -------------------
def init_db():
    conn = sqlite3.connect("budgetflow.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Expenses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        description TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        date TEXT NOT NULL
    )
    """)

    # Savings table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS savings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        goal_name TEXT NOT NULL,
        target_amount REAL NOT NULL,
        saved_amount REAL NOT NULL
    )
    """)

    # Scheduled expenses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scheduled (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        expense_name TEXT NOT NULL,
        amount REAL NOT NULL,
        due_date TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


# -------------------
# Main App Class
# -------------------
class BudgetApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Budget Flow")
        self.geometry("500x500")
        self.current_user = None
        self.frames = {}

        for F in (LoginPage, DashboardPage, ExpensesPage, SavingsPage, ScheduledPage):
            frame = F(self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(LoginPage)

    def show_frame(self, page_class):
        frame = self.frames[page_class]
        frame.tkraise()

        # refresh lists when switching to pages that provide loaders
        if hasattr(frame, "load_expenses"):
            try:
                frame.load_expenses()
            except Exception:
                pass
        if hasattr(frame, "load_goals"):
            try:
                frame.load_goals()
            except Exception:
                pass
        if hasattr(frame, "load_scheduled"):
            try:
                frame.load_scheduled()
            except Exception:
                pass


# -------------------
# Pages
# -------------------
class LoginPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#f1f8e9")  # light green background
        tk.Label(self, text="Budget Flow Login", font=("Arial", 16, "bold"),
                 bg="#f1f8e9", fg="#2e7d32").pack(pady=10)

        tk.Label(self, text="Username:", bg="#f1f8e9").pack()
        self.entry_username = tk.Entry(self)
        self.entry_username.pack()

        tk.Label(self, text="Email:", bg="#f1f8e9").pack()
        self.entry_email = tk.Entry(self)
        self.entry_email.pack()

        tk.Label(self, text="Password:", bg="#f1f8e9").pack()
        self.entry_password = tk.Entry(self, show="*")
        self.entry_password.pack()

        tk.Button(self, text="Login / Register", bg="#4caf50", fg="white",
                  font=("Arial", 11, "bold"), command=self.login_user).pack(pady=10)

    def login_user(self):
        username = self.entry_username.get().strip()
        email = self.entry_email.get().strip()
        password = self.entry_password.get().strip()

        if username == "" or email == "" or password == "":
            messagebox.showerror("Error", "All fields are required")
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()

        # Check if user already exists
        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()

        if user:
            # User exists → check password
            if user[3] == password:  # column 3 is password
                messagebox.showinfo("Login Success", f"✅ Welcome back {username}!")
                self.master.current_user = username
                self.master.show_frame(DashboardPage)
            else:
                messagebox.showerror("Error", "❌ Wrong password!")
        else:
            # New user → register
            cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                           (username, email, password))
            conn.commit()
            messagebox.showinfo("Success", f"✅ Welcome {username}! Registered successfully.")
            self.master.current_user = username
            self.master.show_frame(DashboardPage)

        conn.close()


class DashboardPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#e3f2fd")  # light blue background

        # Title
        tk.Label(self, text="Dashboard", font=("Arial", 16, "bold"),
                 bg="#e3f2fd", fg="#0d47a1").pack(pady=20)

        # Buttons with light backgrounds + dark text
        tk.Button(self, text="Expenses", width=25, bg="#bbdefb", fg="black",
                  font=("Arial", 12, "bold"),
                  command=lambda: master.show_frame(ExpensesPage)).pack(pady=5)

        tk.Button(self, text="Savings", width=25, bg="#c8e6c9", fg="black",
                  font=("Arial", 12, "bold"),
                  command=lambda: master.show_frame(SavingsPage)).pack(pady=5)

        tk.Button(self, text="Scheduled Expenses", width=25, bg="#ffe0b2", fg="black",
                  font=("Arial", 12, "bold"),
                  command=lambda: master.show_frame(ScheduledPage)).pack(pady=5)

        tk.Button(self, text="Logout", width=25, bg="#ffcdd2", fg="black",
                  font=("Arial", 12, "bold"),
                  command=self.logout).pack(pady=10)

    def logout(self):
        self.master.current_user = None
        self.master.show_frame(LoginPage)


class ExpensesPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#fff3e0")  # soft orange background

        tk.Label(self, text="📑 Expenses Page", font=("Arial", 14, "bold"),
                 bg="#fff3e0", fg="red").pack(pady=10)

        tk.Label(self, text="Description:", bg="#fff3e0").pack()
        self.entry_desc = tk.Entry(self, width=40)
        self.entry_desc.pack()

        tk.Label(self, text="Amount:", bg="#fff3e0").pack()
        self.entry_amount = tk.Entry(self, width=20)
        self.entry_amount.pack()

        tk.Label(self, text="Category:", bg="#fff3e0").pack()
        self.entry_cat = tk.Entry(self, width=30)
        self.entry_cat.pack()

        tk.Button(self, text="Add Expense", bg="#fb8c00", fg="white",
                  font=("Arial", 11, "bold"), command=self.add_expense).pack(pady=10)

        # Update button
        tk.Button(self, text="Update Selected Expense", bg="#ff7043", fg="white",
                  font=("Arial", 10, "bold"), command=self.update_expense).pack(pady=5)

        self.expenses_list = tk.Listbox(self, width=60)
        self.expenses_list.pack(pady=10)

        # Bind selection so entries fill when user selects an item
        self.expenses_list.bind("<<ListboxSelect>>", self.on_select_expense)
        self.selected_expense_id = None

        # Back button
        tk.Button(self, text="⬅ Back to Dashboard", bg="#1976d2", fg="white",
                  font=("Arial", 12, "bold"), height=2, width=25,
                  command=lambda: master.show_frame(DashboardPage)).pack(pady=20)

        # initial load
        # load_expenses will be called automatically when the page is shown,
        # but we also call it here for first-time initialization
        self.load_expenses()

    def add_expense(self):
        desc = self.entry_desc.get().strip()
        amount = self.entry_amount.get().strip()
        cat = self.entry_cat.get().strip()
        date = datetime.date.today().strftime("%Y-%m-%d")
        username = self.master.current_user

        if desc == "" or amount == "" or cat == "":
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            amount_val = float(amount)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO expenses (username, description, amount, category, date) VALUES (?, ?, ?, ?, ?)",
                       (username, desc, amount_val, cat, date))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Expense added successfully ✅")
        self.load_expenses()

    def load_expenses(self):
        self.expenses_list.delete(0, tk.END)
        username = self.master.current_user

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, description, amount, category, date FROM expenses WHERE username=?", (username,))
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            expense_id, description, amount, category, date = row
            display = f"{date} | {category} | {description} - ₦{amount}"
            # store id as prefix so we can retrieve it later
            self.expenses_list.insert(tk.END, f"{expense_id}|{display}")

    def on_select_expense(self, event):
        sel = self.expenses_list.curselection()
        if not sel:
            return
        item = self.expenses_list.get(sel[0])
        try:
            expense_id_str = item.split("|", 1)[0]
            expense_id = int(expense_id_str)
        except Exception:
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("SELECT description, amount, category, date FROM expenses WHERE id=?", (expense_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            desc, amount, cat, date = row
            # populate entries
            self.entry_desc.delete(0, tk.END)
            self.entry_desc.insert(0, desc)
            self.entry_amount.delete(0, tk.END)
            self.entry_amount.insert(0, str(amount))
            self.entry_cat.delete(0, tk.END)
            self.entry_cat.insert(0, cat)
            self.selected_expense_id = expense_id

    def update_expense(self):
        if not self.selected_expense_id:
            messagebox.showerror("Error", "Select an expense from the list first")
            return

        desc = self.entry_desc.get().strip()
        amount = self.entry_amount.get().strip()
        cat = self.entry_cat.get().strip()
        date = datetime.date.today().strftime("%Y-%m-%d")

        if desc == "" or amount == "" or cat == "":
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            amount_val = float(amount)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE expenses
            SET description=?, amount=?, category=?, date=?
            WHERE id=? AND username=?
        """, (desc, amount_val, cat, date, self.selected_expense_id, self.master.current_user))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Expense updated ✅")
        # reload and clear selected id
        self.selected_expense_id = None
        self.load_expenses()


class SavingsPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#fce4ec")  # soft pink background

        tk.Label(self, text="💰 Savings Page", font=("Arial", 14, "bold"),
                 bg="#fce4ec", fg="#880e4f").pack(pady=10)

        tk.Label(self, text="Goal Name:", bg="#fce4ec").pack()
        self.entry_goal = tk.Entry(self, width=40)
        self.entry_goal.pack()

        tk.Label(self, text="Target Amount:", bg="#fce4ec").pack()
        self.entry_target = tk.Entry(self, width=30)
        self.entry_target.pack()

        tk.Label(self, text="Saved Amount:", bg="#fce4ec").pack()
        self.entry_saved = tk.Entry(self, width=30)
        self.entry_saved.pack()

        # Add button
        tk.Button(self, text="Add Goal", bg="#c2185b", fg="white",
                  font=("Arial", 11, "bold"), command=self.add_goal).pack(pady=10)

        # Update button (select in list then edit entries then click Update)
        tk.Button(self, text="Update Selected Goal", bg="#8e24aa", fg="white",
                  font=("Arial", 10, "bold"), command=self.update_goal).pack(pady=5)

        self.savings_list = tk.Listbox(self, width=60)
        self.savings_list.pack(pady=10)

        # Bind selection to load data into entries
        self.savings_list.bind("<<ListboxSelect>>", self.on_select_goal)
        self.selected_goal_id = None

        # Back button
        tk.Button(self, text="⬅ Back to Dashboard", bg="#1976d2", fg="white",
                  font=("Arial", 12, "bold"), height=2, width=25,
                  command=lambda: master.show_frame(DashboardPage)).pack(pady=20)

        # initial load
        self.load_goals()

    def add_goal(self):
        goal = self.entry_goal.get().strip()
        target = self.entry_target.get().strip()
        saved = self.entry_saved.get().strip()
        username = self.master.current_user

        if goal == "" or target == "" or saved == "":
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            target_val = float(target)
            saved_val = float(saved)
        except ValueError:
            messagebox.showerror("Error", "Target and Saved must be numbers")
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO savings (username, goal_name, target_amount, saved_amount) VALUES (?, ?, ?, ?)",
                       (username, goal, target_val, saved_val))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Savings goal added successfully ✅")
        self.load_goals()

    def load_goals(self):
        self.savings_list.delete(0, tk.END)
        username = self.master.current_user

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, goal_name, target_amount, saved_amount FROM savings WHERE username=?", (username,))
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            goal_id, goal_name, target, saved = row
            progress = (saved / target) * 100 if target and target > 0 else 0
            display = f"{goal_name}: Saved ₦{saved} / ₦{target} ({progress:.1f}%)"
            self.savings_list.insert(tk.END, f"{goal_id}|{display}")

    def on_select_goal(self, event):
        sel = self.savings_list.curselection()
        if not sel:
            return
        item = self.savings_list.get(sel[0])
        try:
            goal_id = int(item.split("|", 1)[0])
        except Exception:
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("SELECT goal_name, target_amount, saved_amount FROM savings WHERE id=?", (goal_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            goal_name, target, saved = row
            self.entry_goal.delete(0, tk.END)
            self.entry_goal.insert(0, goal_name)
            self.entry_target.delete(0, tk.END)
            self.entry_target.insert(0, str(target))
            self.entry_saved.delete(0, tk.END)
            self.entry_saved.insert(0, str(saved))
            self.selected_goal_id = goal_id

    def update_goal(self):
        if not self.selected_goal_id:
            messagebox.showerror("Error", "Select a goal from the list first")
            return

        goal = self.entry_goal.get().strip()
        target = self.entry_target.get().strip()
        saved = self.entry_saved.get().strip()

        if goal == "" or target == "" or saved == "":
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            target_val = float(target)
            saved_val = float(saved)
        except ValueError:
            messagebox.showerror("Error", "Target and Saved must be numbers")
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE savings
            SET goal_name=?, target_amount=?, saved_amount=?
            WHERE id=? AND username=?
        """, (goal, target_val, saved_val, self.selected_goal_id, self.master.current_user))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Goal updated ✅")
        self.selected_goal_id = None
        self.load_goals()


class ScheduledPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#ede7f6")  # soft purple background

        tk.Label(self, text="📅 Scheduled Expenses Page", font=("Arial", 14, "bold"),
                 bg="#ede7f6", fg="#311b92").pack(pady=10)

        tk.Label(self, text="Expense Name:", bg="#ede7f6").pack()
        self.entry_name = tk.Entry(self)
        self.entry_name.pack()

        tk.Label(self, text="Amount:", bg="#ede7f6").pack()
        self.entry_amount = tk.Entry(self)
        self.entry_amount.pack()

        tk.Label(self, text="Due Date (YYYY-MM-DD):", bg="#ede7f6").pack()
        self.entry_date = tk.Entry(self)
        self.entry_date.pack()

        tk.Button(self, text="Add Scheduled Expense", bg="#5e35b1", fg="white",
                  font=("Arial", 11, "bold"), command=self.add_scheduled).pack(pady=10)

        self.scheduled_list = tk.Listbox(self, width=60)
        self.scheduled_list.pack(pady=10)

        # Back button
        tk.Button(self, text="⬅ Back to Dashboard", bg="#1976d2", fg="white",
                  font=("Arial", 12, "bold"), height=2, width=25,
                  command=lambda: master.show_frame(DashboardPage)).pack(pady=20)

        self.load_scheduled()

    def add_scheduled(self):
        name = self.entry_name.get()
        amount = self.entry_amount.get()
        due_date = self.entry_date.get()
        username = self.master.current_user

        if name == "" or amount == "" or due_date == "":
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            amount_val = float(amount)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")
            return

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO scheduled (username, expense_name, amount, due_date) VALUES (?, ?, ?, ?)",
                       (username, name, amount_val, due_date))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Scheduled expense added ✅")
        self.load_scheduled()

    def load_scheduled(self):
        self.scheduled_list.delete(0, tk.END)
        username = self.master.current_user

        conn = sqlite3.connect("budgetflow.db")
        cursor = conn.cursor()
        cursor.execute("SELECT expense_name, amount, due_date FROM scheduled WHERE username=?", (username,))
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            name, amount, due_date = row
            self.scheduled_list.insert(tk.END, f"{due_date} | {name} - ₦{amount}")


# -------------------
# Run the App
# -------------------
init_db()
app = BudgetApp()
app.mainloop()