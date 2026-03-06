import tkinter as tk
from tkinter import messagebox
import json
import os
import random
import string
import hashlib
import base64
from cryptography.fernet import Fernet
import pyperclip

DATA_FILE = "vault.json"


# Generate encryption key
def generate_key(master_password):
    key = hashlib.sha256(master_password.encode()).digest()
    return base64.urlsafe_b64encode(key)


# Load vault
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as file:
        return json.load(file)


# Save vault
def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


# Password generator
def generate_password():
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    password = "".join(random.choice(characters) for i in range(12))

    password_entry.delete(0, tk.END)
    password_entry.insert(0, password)


# Save login
def save_login():
    website = website_entry.get()
    username = username_entry.get()
    password = password_entry.get()

    if not website or not username or not password:
        messagebox.showwarning("Warning", "Fill all fields")
        return

    encrypted = fernet.encrypt(password.encode()).decode()

    data = load_data()

    data[website] = {
        "username": username,
        "password": encrypted
    }

    save_data(data)

    messagebox.showinfo("Success", "Login saved")


# Search login
def search_login():
    website = website_entry.get()

    data = load_data()

    if website in data:
        username = data[website]["username"]
        encrypted = data[website]["password"]

        decrypted = fernet.decrypt(encrypted.encode()).decode()

        username_entry.delete(0, tk.END)
        username_entry.insert(0, username)

        password_entry.delete(0, tk.END)
        password_entry.insert(0, decrypted)

    else:
        messagebox.showinfo("Not Found", "No login saved")


# Copy password
def copy_password():
    password = password_entry.get()
    pyperclip.copy(password)
    messagebox.showinfo("Copied", "Password copied to clipboard")


# ---------------------------
# Login Screen
# ---------------------------

def login():
    global fernet

    master = master_entry.get()

    if master == "":
        messagebox.showwarning("Warning", "Enter master password")
        return

    key = generate_key(master)
    fernet = Fernet(key)

    login_window.destroy()
    open_manager()


# ---------------------------
# Main Manager Window
# ---------------------------

def open_manager():
    global website_entry, username_entry, password_entry

    root = tk.Tk()
    root.title("Advanced Password Manager")
    root.geometry("400x300")

    tk.Label(root, text="Website").pack()
    website_entry = tk.Entry(root, width=35)
    website_entry.pack()

    tk.Button(root, text="Search", command=search_login).pack(pady=2)

    tk.Label(root, text="Username").pack()
    username_entry = tk.Entry(root, width=35)
    username_entry.pack()

    tk.Label(root, text="Password").pack()
    password_entry = tk.Entry(root, width=35)
    password_entry.pack()

    tk.Button(root, text="Generate Password", command=generate_password).pack(pady=5)

    tk.Button(root, text="Save Login", command=save_login).pack(pady=5)

    tk.Button(root, text="Copy Password", command=copy_password).pack(pady=5)

    root.mainloop()


# ---------------------------
# Start Login Window
# ---------------------------

login_window = tk.Tk()
login_window.title("Master Login")
login_window.geometry("300x150")

tk.Label(login_window, text="Enter Master Password").pack(pady=10)

master_entry = tk.Entry(login_window, show="*", width=25)
master_entry.pack()

tk.Button(login_window, text="Unlock Vault", command=login).pack(pady=10)

login_window.mainloop()