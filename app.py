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

TAXI_RATES = {"Standard": 1.0, "Maxi": 1.5, "Premium": 2.0}

def calculate_fare(km, taxi_type):
    # base fare TT$20 + TT$8 per km, times the taxi type multiplier
    return round((20 + 8 * km) * TAXI_RATES[taxi_type], 2)

def show_home():
    clear()
    root.geometry("700x600")
    tk.Label(root, text=f"Welcome, {current_user[1]}", font=("Arial", 16)).pack(pady=10)

    form = tk.Frame(root)
    form.pack(pady=5)

    tk.Label(form, text="Pickup").grid(row=0, column=0, sticky="e", padx=5, pady=3)
    pickup = tk.Entry(form, width=30)
    pickup.grid(row=0, column=1)

    tk.Label(form, text="Drop-off").grid(row=1, column=0, sticky="e", padx=5, pady=3)
    dropoff = tk.Entry(form, width=30)
    dropoff.grid(row=1, column=1)

    tk.Label(form, text="Time (YYYY-MM-DD HH:MM)").grid(row=2, column=0, sticky="e", padx=5, pady=3)
    when = tk.Entry(form, width=30)
    when.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
    when.grid(row=2, column=1)

    tk.Label(form, text="Distance (km)").grid(row=3, column=0, sticky="e", padx=5, pady=3)
    km = tk.Entry(form, width=30)
    km.grid(row=3, column=1)

    tk.Label(form, text="Taxi type").grid(row=4, column=0, sticky="e", padx=5, pady=3)
    taxi = ttk.Combobox(form, values=list(TAXI_RATES), state="readonly", width=27)
    taxi.set("Standard")
    taxi.grid(row=4, column=1)

    fare_label = tk.Label(root, text="Estimated fare: TT$0.00", font=("Arial", 12))
    fare_label.pack(pady=5)

    def get_fare():
        try:
            fare = calculate_fare(float(km.get()), taxi.get())
        except ValueError:
            messagebox.showerror("Error", "Enter the distance as a number, e.g. 12.5")
            return None
        fare_label.config(text=f"Estimated fare: TT${fare:.2f}")
        return fare

    def load_bookings():
        tree.delete(*tree.get_children())
        for row in db.get_user_bookings(current_user[0]):
            tree.insert("", "end", values=row)

    def do_book():
        if not pickup.get().strip() or not dropoff.get().strip():
            messagebox.showerror("Error", "Enter a pickup and drop-off")
            return
        try:
            when_dt = datetime.strptime(when.get().strip(), "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showerror("Error", "Time must look like 2026-12-10 09:00")
            return
        fare = get_fare()
        if fare is None:
            return
        db.create_booking(current_user[0], pickup.get().strip(), dropoff.get().strip(),
                          when_dt, taxi.get(), fare)
        messagebox.showinfo("Booked", f"Taxi requested. Fare: TT${fare:.2f}")
        load_bookings()

    def do_cancel():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Select one", "Click a booking in the list first")
            return
        values = tree.item(sel[0])["values"]
        if values[3] not in ("Pending", "Assigned"):
            messagebox.showwarning("Cannot cancel", f"This booking is already {values[3]}")
            return
        db.cancel_booking(values[0])
        load_bookings()

    def do_logout():
        global current_user
        current_user = None
        show_login()

    btns = tk.Frame(root)
    btns.pack(pady=5)
    tk.Button(btns, text="Calculate fare", command=get_fare).pack(side="left", padx=5)
    tk.Button(btns, text="Book taxi", command=do_book).pack(side="left", padx=5)

    tk.Label(root, text="My bookings", font=("Arial", 12)).pack(pady=(10, 0))
    cols = ("ID", "Pickup", "Drop-off", "Status", "Fare")
    tree = ttk.Treeview(root, columns=cols, show="headings", height=8)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=60 if c in ("ID", "Fare") else 150)
    tree.pack(padx=10, pady=5)

    btns2 = tk.Frame(root)
    btns2.pack(pady=5)
    tk.Button(btns2, text="Cancel selected", command=do_cancel).pack(side="left", padx=5)
    tk.Button(btns2, text="Refresh", command=load_bookings).pack(side="left", padx=5)
    tk.Button(btns2, text="Logout", command=do_logout).pack(side="left", padx=5)

    load_bookings()

show_login()
root.mainloop()