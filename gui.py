# gui.py
import os
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk, filedialog
from auth import register_user, login_user, get_user, get_all_users
from backend import get_balance, deposit, withdraw, get_transactions
from otp import generate_otp, is_otp_valid
from reportlab.pdfgen import canvas
from datetime import datetime

# default admin credentials
ADMIN_EMAIL = "admin@bank.com"
ADMIN_PASSWORD = "Admin@123"

# ensure receipts folder exists
RECEIPTS_DIR = os.path.join(os.path.dirname(__file__), "receipts")
if not os.path.exists(RECEIPTS_DIR):
    os.makedirs(RECEIPTS_DIR, exist_ok=True)

class LoginWindow:
    def __init__(self, root):
        self.root = root
        root.title("Bank - Login")
        root.configure(bg="#e3f2fd")
        root.geometry("360x240")
        root.resizable(False, False)

        tk.Label(root, text="Email:", bg="#e3f2fd").pack(pady=(18,0))
        self.email_entry = tk.Entry(root, width=40)
        self.email_entry.pack()

        tk.Label(root, text="Password:", bg="#e3f2fd").pack(pady=(8,0))
        self.password_entry = tk.Entry(root, show="*", width=40)
        self.password_entry.pack()

        tk.Button(root, text="Login", width=14, command=self.login).pack(pady=10)
        tk.Button(root, text="Register", width=14, command=self.open_register).pack()

        # for demo OTP: store OTP state here
        self._otp_store = {}

    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        # Admin login shortcut
        if email.lower() == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            messagebox.showinfo("Admin Login", "Admin logged in.")
            self.root.withdraw()
            AdminDashboard(self.root).show()
            return

        ok, msg = login_user(email, password)
        if not ok:
            messagebox.showerror("Login failed", msg)
            return

        # Generate demo OTP and show simulated SMS dialog
        otp, expiry = generate_otp()
        self._otp_store[email] = (otp, expiry)
        # Simulate sending SMS: show info that OTP sent and print to console (debug)
        messagebox.showinfo("OTP Sent", f"An OTP has been sent to your registered mobile number.\n(For demo the OTP is shown in console.)")
        print(f"[DEMO SMS] OTP for {email}: {otp} (expires in 5 minutes)")

        # Prompt user for otp
        provided = simpledialog.askstring("Enter OTP", "Enter the OTP sent to your phone:")
        if provided is None:
            messagebox.showwarning("OTP", "OTP entry cancelled.")
            return
        ok2, msg2 = is_otp_valid(otp, expiry, provided.strip())
        if not ok2:
            messagebox.showerror("OTP failed", msg2)
            return

        messagebox.showinfo("Login", "Login successful!")
        self.root.withdraw()
        app = BankApp(self.root, email)
        app.show()

    def open_register(self):
        RegisterWindow(self.root)

class RegisterWindow:
    def __init__(self, parent):
        self.top = tk.Toplevel(parent)
        self.top.title("Register")
        self.top.configure(bg="#fff3e0")
        self.top.geometry("380x360")
        self.top.resizable(False, False)

        tk.Label(self.top, text="Name:", bg="#fff3e0").pack(pady=(12,0))
        self.name_entry = tk.Entry(self.top, width=45)
        self.name_entry.pack()

        tk.Label(self.top, text="Email:", bg="#fff3e0").pack(pady=(8,0))
        self.email_entry = tk.Entry(self.top, width=45)
        self.email_entry.pack()

        tk.Label(self.top, text="Phone (10 digits):", bg="#fff3e0").pack(pady=(8,0))
        self.phone_entry = tk.Entry(self.top, width=45)
        self.phone_entry.pack()

        tk.Label(self.top, text="Password:", bg="#fff3e0").pack(pady=(8,0))
        self.password_entry = tk.Entry(self.top, show="*", width=45)
        self.password_entry.pack()

        tk.Button(self.top, text="Register", width=14, command=self.register).pack(pady=16)

    def register(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        password = self.password_entry.get()
        ok, msg = register_user(name, email, phone, password)
        if ok:
            messagebox.showinfo("Success", msg)
            self.top.destroy()
        else:
            messagebox.showerror("Error", msg)

class BankApp:
    def __init__(self, root, email):
        self.root = root
        self.email = email
        self.window = tk.Toplevel(self.root)
        self.window.title("Bank - Account")
        self.window.geometry("420x360")
        self.window.configure(bg="#f1f8e9")
        self.window.protocol("WM_DELETE_WINDOW", self.logout)
        self.window.resizable(False, False)

        self.name_label = tk.Label(self.window, text="", font=("Helvetica", 12, "bold"), bg="#f1f8e9")
        self.name_label.pack(pady=(10,4))

        self.balance_var = tk.StringVar()
        tk.Label(self.window, textvariable=self.balance_var, font=("Helvetica", 14), bg="#f1f8e9").pack(pady=(4,10))

        btn_frame = tk.Frame(self.window, bg="#f1f8e9")
        btn_frame.pack(pady=6)

        tk.Button(btn_frame, text="Deposit", width=12, command=self.handle_deposit).grid(row=0, column=0, padx=8)
        tk.Button(btn_frame, text="Withdraw", width=12, command=self.handle_withdraw).grid(row=0, column=1, padx=8)
        tk.Button(btn_frame, text="Statement (PDF)", width=18, command=self.generate_statement).grid(row=1, column=0, columnspan=2, pady=8)
        tk.Button(btn_frame, text="Refresh", width=12, command=self.refresh_balance).grid(row=2, column=0, pady=8)
        tk.Button(btn_frame, text="Logout", width=12, command=self.logout).grid(row=2, column=1, pady=8)

        self.refresh_balance()

    def show(self):
        user = get_user(self.email)
        name = user.get("name", "User") if user else "User"
        self.name_label.config(text=f"Welcome, {name}")
        self.window.deiconify()

    def refresh_balance(self):
        try:
            bal = get_balance(self.email)
            self.balance_var.set(f"Balance: ₹{bal:.2f}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def handle_deposit(self):
        try:
            amt = simpledialog.askfloat("Deposit", "Enter amount to deposit:", minvalue=0.01)
            if amt is None:
                return
            ok, msg = deposit(self.email, float(amt))
            if ok:
                messagebox.showinfo("Success", msg)
                # ask if want receipt
                if messagebox.askyesno("Receipt", "Do you want a PDF receipt for this transaction?"):
                    self._generate_transaction_receipt("Deposit", float(amt))
            else:
                messagebox.showerror("Failed", msg)
            self.refresh_balance()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def handle_withdraw(self):
        try:
            amt = simpledialog.askfloat("Withdraw", "Enter amount to withdraw:", minvalue=0.01)
            if amt is None:
                return
            ok, msg = withdraw(self.email, float(amt))
            if ok:
                messagebox.showinfo("Success", msg)
                if messagebox.askyesno("Receipt", "Do you want a PDF receipt for this transaction?"):
                    self._generate_transaction_receipt("Withdraw", float(amt))
            else:
                messagebox.showerror("Failed", msg)
            self.refresh_balance()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _generate_transaction_receipt(self, txn_type, amount):
        user = get_user(self.email)
        if not user:
            messagebox.showerror("Error", "User not found.")
            return
        name = user.get("name", "")
        phone = user.get("phone", "")
        balance = user.get("balance", 0.0)
        # create pdf file name
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.email.replace('@','_at_')}_{txn_type}_{ts}.pdf"
        filepath = os.path.join(RECEIPTS_DIR, filename)
        try:
            c = canvas.Canvas(filepath)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(40, 800, "Bank Transaction Receipt")
            c.setFont("Helvetica", 11)
            c.drawString(40, 780, f"Date & Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            c.drawString(40, 760, f"Name: {name}")
            c.drawString(40, 740, f"Email: {self.email}")
            c.drawString(40, 720, f"Phone: {phone}")
            c.drawString(40, 700, f"Transaction: {txn_type}")
            c.drawString(40, 680, f"Amount: ₹{amount:.2f}")
            c.drawString(40, 660, f"Balance after transaction: ₹{float(balance):.2f}")
            c.drawString(40, 620, "Thank you for banking with us.")
            c.showPage()
            c.save()
            messagebox.showinfo("Receipt saved", f"Receipt saved to:\n{filepath}")
        except Exception as e:
            messagebox.showerror("PDF Error", f"Failed to generate receipt: {e}")

    def generate_statement(self):
        # Generate a statement PDF containing all transactions
        txns = get_transactions(self.email)
        user = get_user(self.email)
        if not user:
            messagebox.showerror("Error", "User not found.")
            return
        name = user.get("name", "")
        phone = user.get("phone", "")
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.email.replace('@','_at_')}_statement_{ts}.pdf"
        filepath = os.path.join(RECEIPTS_DIR, filename)
        try:
            c = canvas.Canvas(filepath)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(40, 800, "Bank Statement")
            c.setFont("Helvetica", 11)
            c.drawString(40, 780, f"Name: {name}")
            c.drawString(40, 760, f"Email: {self.email}")
            c.drawString(40, 740, f"Phone: {phone}")
            c.drawString(40, 720, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            y = 700
            c.setFont("Helvetica-Bold", 10)
            c.drawString(40, y, "Type")
            c.drawString(120, y, "Amount")
            c.drawString(220, y, "Date & Time")
            c.setFont("Helvetica", 10)
            y -= 18
            for t in txns:
                if y < 60:
                    c.showPage()
                    y = 800
                c.drawString(40, y, str(t.get("type", "")))
                c.drawString(120, y, f"₹{float(t.get('amount',0)):.2f}")
                c.drawString(220, y, t.get("datetime", ""))
                y -= 16
            c.showPage()
            c.save()
            messagebox.showinfo("Statement saved", f"Statement PDF saved to:\n{filepath}")
        except Exception as e:
            messagebox.showerror("PDF Error", f"Failed to generate statement: {e}")

    def logout(self):
        self.window.destroy()
        self.root.deiconify()

class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.window = tk.Toplevel(self.root)
        self.window.title("Admin Dashboard")
        self.window.geometry("700x450")
        self.window.configure(bg="#ffffff")
        self.window.protocol("WM_DELETE_WINDOW", self.logout)
        self.window.resizable(True, True)

        heading = tk.Label(self.window, text="Bank Admin - All Customers", font=("Helvetica", 14, "bold"), bg="#ffffff")
        heading.pack(pady=8)

        # Treeview for users
        cols = ("name", "email", "phone", "balance")
        self.tree = ttk.Treeview(self.window, columns=cols, show="headings", height=15)
        self.tree.heading("name", text="Name")
        self.tree.heading("email", text="Email")
        self.tree.heading("phone", text="Phone")
        self.tree.heading("balance", text="Balance (₹)")
        self.tree.column("name", width=180)
        self.tree.column("email", width=200)
        self.tree.column("phone", width=110)
        self.tree.column("balance", width=100, anchor="e")
        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

        btn_frame = tk.Frame(self.window, bg="#ffffff")
        btn_frame.pack(pady=6)
        tk.Button(btn_frame, text="Refresh", width=12, command=self.populate).grid(row=0, column=0, padx=6)
        tk.Button(btn_frame, text="View Transactions", width=14, command=self.view_transactions).grid(row=0, column=1, padx=6)
        tk.Button(btn_frame, text="Export CSV", width=12, command=self.export_csv).grid(row=0, column=2, padx=6)
        tk.Button(btn_frame, text="Logout", width=12, command=self.logout).grid(row=0, column=3, padx=6)

    def show(self):
        self.populate()
        self.window.deiconify()

    def populate(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        users = get_all_users()
        for email, u in users.items():
            # skip admin if present in users
            if email.lower() == ADMIN_EMAIL:
                continue
            self.tree.insert("", "end", values=(u.get("name",""), email, u.get("phone",""), f"{float(u.get('balance',0.0)):.2f}"))

    def view_transactions(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a user row to view transactions.")
            return
        item = self.tree.item(sel[0])
        email = item["values"][1]
        txns = get_transactions(email)
        # show in a simple new window
        top = tk.Toplevel(self.window)
        top.title(f"Transactions - {email}")
        top.geometry("520x400")
        top.resizable(True, True)
        cols = ("type", "amount", "datetime")
        tr = ttk.Treeview(top, columns=cols, show="headings", height=18)
        tr.heading("type", text="Type")
        tr.heading("amount", text="Amount (₹)")
        tr.heading("datetime", text="Date & Time")
        tr.column("type", width=120)
        tr.column("amount", width=120, anchor="e")
        tr.column("datetime", width=240)
        tr.pack(padx=8, pady=8, fill="both", expand=True)
        for t in txns:
            tr.insert("", "end", values=(t.get("type",""), f"{float(t.get('amount',0)):.2f}", t.get("datetime","")))

    def export_csv(self):
        users = get_all_users()
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")], title="Save customers CSV")
        if not path:
            return
        try:
            import csv
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Name","Email","Phone","Balance"])
                for email, u in users.items():
                    if email.lower() == ADMIN_EMAIL:
                        continue
                    writer.writerow([u.get("name",""), email, u.get("phone",""), f"{float(u.get('balance',0.0)):.2f}"])
            messagebox.showinfo("Exported", f"Customers exported to:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export CSV: {e}")

    def logout(self):
        self.window.destroy()
        self.root.deiconify()
