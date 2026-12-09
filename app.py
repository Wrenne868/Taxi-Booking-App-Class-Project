import tkinter as tk
from tkinter import messagebox
import db

from tkinter import ttk
from datetime import datetime

current_user = None

root = tk.Tk()
root.title("Taxi Booking System")
root.geometry("400x350")

root.lift()
root.attributes("-topmost", True)
root.after(500, lambda: root.attributes("-topmost", False))

def clear():
    for w in root.winfo_children():
        w.destroy()

def show_login():
    clear()
    root.geometry("400x350")
    tk.Label(root, text="Login", font=("Arial", 18)).pack(pady=15)
    tk.Label(root, text="Email").pack()
    email = tk.Entry(root, width=30)
    email.pack()
    tk.Label(root, text="Password").pack()
    pw = tk.Entry(root, width=30, show="*")
    pw.pack()

    def do_login():
        global current_user
        user = db.login_user(email.get(), pw.get())
        if user:
            current_user = user
            show_home()
        else:
            messagebox.showerror("Error", "Wrong email or password")

    tk.Button(root, text="Login", command=do_login).pack(pady=10)
    tk.Button(root, text="Register", command=show_register).pack()

def show_register():
    clear()
    tk.Label(root, text="Register", font=("Arial", 18)).pack(pady=15)
    fields = {}
    for label in ["Full name", "Phone", "Email", "Password"]:
        tk.Label(root, text=label).pack()
        e = tk.Entry(root, width=30, show="*" if label == "Password" else "")
        e.pack()
        fields[label] = e

    def do_register():
        try:
            db.register_user(fields["Full name"].get(), fields["Phone"].get(),
                             fields["Email"].get(), fields["Password"].get())
            messagebox.showinfo("Done", "Account created. Please log in.")
            show_login()
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    tk.Button(root, text="Create account", command=do_register).pack(pady=10)
    tk.Button(root, text="Back", command=show_login).pack()

def show_home():
    clear()
    tk.Label(root, text=f"Welcome, {current_user[1]}", font=("Arial", 16)).pack(pady=20)
    tk.Label(root, text="Booking screen coming next").pack()
    tk.Button(root, text="Logout", command=show_login).pack(pady=20)

show_login()
root.mainloop()