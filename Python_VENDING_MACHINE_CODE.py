import tkinter as tk
from tkinter import messagebox, filedialog
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# ---------------- DATA ---------------- #

ITEMS = {
    "Snacks": [
        ("Chips", 20, "🥔"),
        ("Nachos", 30, "🌮"),
        ("Biscuit", 15, "🍪"),
        ("Popcorn", 25, "🍿"),
        ("Crackers", 18, "🥨")
    ],
    "Drinks": [
        ("Water", 10, "💧"),
        ("Cola", 35, "🥤"),
        ("Juice", 40, "🧃"),
        ("Energy Drink", 60, "⚡"),
        ("Milk", 25, "🥛")
    ],
    "Candy": [
        ("Chocolate", 25, "🍫"),
        ("Gummy Bears", 20, "🐻"),
        ("Lollipop", 10, "🍭"),
        ("Mint", 5, "🌿"),
        ("Toffee", 8, "🍬")
    ]
}

CASH_NOTES = [10, 20, 50, 100, 200]

cart = []
cash_stack = []
pin_value = ""

# ---------------- RECEIPT ---------------- #

def generate_receipt():
    file = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf")]
    )
    if not file:
        return

    c = canvas.Canvas(file, pagesize=A4)
    w, h = A4
    c.setFont("Helvetica-Bold", 16)
    c.drawString(170, h - 50, "VENDING MACHINE RECEIPT")

    y = h - 100
    c.setFont("Helvetica", 12)
    total = 0

    for name, price, _ in cart:
        c.drawString(80, y, name)
        c.drawString(400, y, f"₹{price}")
        total += price
        y -= 25

    c.line(80, y, 450, y)
    y -= 30
    c.drawString(80, y, f"Total Paid: ₹{total}")
    c.drawString(80, y - 40, "Thank you for using the vending machine!")

    c.save()

# ---------------- CART ---------------- #

def add_to_cart(item):
    cart.append(item)
    update_cart()

def update_cart():
    cart_box.delete(0, tk.END)
    total = 0
    for n, p, i in cart:
        cart_box.insert(tk.END, f"{i} {n} - ₹{p}")
        total += p
    total_label.config(text=f"Total: ₹{total}")

def clear_all():
    cart.clear()
    cash_stack.clear()
    clear_pin()
    update_cart()
    update_cash()
    dispenser_label.config(text="🟦 Dispenser Empty")

# ---------------- CASH ---------------- #

def insert_cash(note):
    cash_stack.append(note)
    update_cash()

def retract_cash():
    if cash_stack:
        cash_stack.pop()
        update_cash()

def update_cash():
    cash_label.config(text=f"Cash Paid: ₹{sum(cash_stack)}")
    notes_label.config(text=f"Notes: {cash_stack}")

def confirm_cash():
    if sum(cash_stack) < sum(i[1] for i in cart):
        messagebox.showerror("Error", "Insufficient Cash")
        return
    dispense_items()

# ---------------- CARD ---------------- #

def press_pin(num):
    global pin_value
    if len(pin_value) < 4:
        pin_value += str(num)
        pin_display.config(text="*" * len(pin_value))

def clear_pin():
    global pin_value
    pin_value = ""
    pin_display.config(text="")

def confirm_card():
    if len(pin_value) != 4:
        messagebox.showerror("Error", "Enter 4-digit PIN")
        return
    dispense_items()

# ---------------- DISPENSER ---------------- #

def dispense_items(step=0):
    if step == 0:
        dispenser_label.config(text="📦 Dispensing...")
        root.after(600, dispense_items, 1)
    elif step == 1:
        dispensed = "  ".join(i[2] for i in cart)
        dispenser_label.config(text=f"⬇ {dispensed}")
        root.after(800, dispense_items, 2)
    else:
        ask_receipt()

def ask_receipt():
    if messagebox.askyesno("Receipt", "Download receipt?"):
        generate_receipt()
    clear_all()

# ---------------- GUI ---------------- #

root = tk.Tk()
root.title("Vending Machine")
root.geometry("950x650")
root.configure(bg="#1e1e1e")

tk.Label(root, text="🟦 PYTHON VENDING MACHINE",
         fg="white", bg="#1e1e1e",
         font=("Arial", 18, "bold")).pack(pady=10)

main = tk.Frame(root, bg="#1e1e1e")
main.pack()

# ITEMS
items_frame = tk.Frame(main, bg="#1e1e1e")
items_frame.grid(row=0, column=0, padx=20)

for cat, items in ITEMS.items():
    tk.Label(items_frame, text=cat, fg="cyan",
             bg="#1e1e1e", font=("Arial", 12, "bold")).pack(anchor="w")
    for it in items:
        tk.Button(items_frame,
                  text=f"{it[2]} {it[0]} ₹{it[1]}",
                  width=25,
                  bg="#2b2b2b",
                  fg="white",
                  command=lambda i=it: add_to_cart(i)).pack(pady=2)

# CART & PAYMENT
cart_frame = tk.Frame(main, bg="#1e1e1e")
cart_frame.grid(row=0, column=1, padx=20)

tk.Label(cart_frame, text="🛒 CART", fg="white",
         bg="#1e1e1e", font=("Arial", 12, "bold")).pack()

cart_box = tk.Listbox(cart_frame, width=30, height=8)
cart_box.pack()

total_label = tk.Label(cart_frame, text="Total: ₹0",
                       fg="white", bg="#1e1e1e")
total_label.pack()

# CASH
cash_label = tk.Label(cart_frame, text="Cash Paid: ₹0",
                      fg="white", bg="#1e1e1e")
cash_label.pack()

notes_label = tk.Label(cart_frame, text="Notes: []",
                       fg="gray", bg="#1e1e1e")
notes_label.pack()

cash_frame = tk.Frame(cart_frame)
cash_frame.pack(pady=5)

for n in CASH_NOTES:
    tk.Button(cash_frame, text=f"₹{n}",
              width=5,
              command=lambda x=n: insert_cash(x)).pack(side=tk.LEFT, padx=2)

tk.Button(cart_frame, text="Retract Note",
          command=retract_cash).pack(pady=3)

tk.Button(cart_frame, text="Confirm Cash Payment",
          command=confirm_cash).pack(pady=5)

# CARD
tk.Label(cart_frame, text="Card PIN",
         fg="white", bg="#1e1e1e").pack()

pin_display = tk.Label(cart_frame, text="", fg="lime",
                       bg="#1e1e1e", font=("Arial", 14))
pin_display.pack()

pin_pad = tk.Frame(cart_frame)
pin_pad.pack()

for i in range(1, 10):
    tk.Button(pin_pad, text=str(i),
              width=4,
              command=lambda x=i: press_pin(x)).grid(row=(i-1)//3, column=(i-1)%3)

tk.Button(pin_pad, text="0", width=4,
          command=lambda: press_pin(0)).grid(row=3, column=1)

tk.Button(cart_frame, text="Clear PIN",
          command=clear_pin).pack(pady=3)

tk.Button(cart_frame, text="Pay by Card",
          command=confirm_card).pack(pady=5)

tk.Button(cart_frame, text="Clear / Reset",
          command=clear_all,
          bg="#444", fg="white").pack(pady=5)

# DISPENSER
dispenser_label = tk.Label(root, text="🟦 Dispenser Empty",
                           fg="yellow", bg="#111",
                           font=("Arial", 14),
                           width=50, height=2)
dispenser_label.pack(pady=15)

root.mainloop()
