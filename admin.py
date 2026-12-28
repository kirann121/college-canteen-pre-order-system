"""
admin.py - Admin Module for Canteen Web Application.
Handles admin authentication and food menu CRUD operations.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MENU_FILE = os.path.join(BASE_DIR, "data", "menu.txt")

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def verify_admin_login(username, password):
    """Authenticates administrator credentials."""
    return username.strip() == ADMIN_USERNAME and password.strip() == ADMIN_PASSWORD


def load_menu():
    """Reads all food items from data/menu.txt."""
    menu = []
    if not os.path.exists(MENU_FILE):
        return menu

    with open(MENU_FILE, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) >= 3:
                try:
                    menu.append({
                        "item_id": parts[0].strip().upper(),
                        "name": parts[1].strip(),
                        "price": float(parts[2].strip())
                    })
                except ValueError:
                    continue
    return menu


def save_menu(menu):
    """Saves menu list back to data/menu.txt."""
    with open(MENU_FILE, "w", encoding="utf-8-sig") as f:
        for item in menu:
            f.write(f"{item['item_id']}|{item['name']}|{item['price']:.2f}\n")


def add_food_item(item_id, name, price):
    """
    Adds a new item to menu.txt.
    Returns (True, message) or (False, error).
    """
    iid = item_id.strip().upper()
    iname = name.strip()

    if not iid or not iname:
        return False, "Item ID and Item Name cannot be empty."

    try:
        iprice = float(price)
        if iprice <= 0:
            return False, "Price must be a positive number."
    except ValueError:
        return False, "Price must be a valid number."

    menu = load_menu()
    if any(m["item_id"] == iid for m in menu):
        return False, f"Item ID '{iid}' already exists in the menu."

    menu.append({"item_id": iid, "name": iname, "price": iprice})
    save_menu(menu)
    return True, f"'{iname}' (Rs. {iprice:.2f}) added to menu successfully."


def update_food_price(item_id, new_price):
    """
    Updates the price of an existing item.
    Returns (True, message) or (False, error).
    """
    iid = item_id.strip().upper()
    try:
        iprice = float(new_price)
        if iprice <= 0:
            return False, "Price must be greater than 0."
    except ValueError:
        return False, "Price must be a valid number."

    menu = load_menu()
    found = False
    item_name = ""
    for item in menu:
        if item["item_id"] == iid:
            item["price"] = iprice
            item_name = item["name"]
            found = True
            break

    if found:
        save_menu(menu)
        return True, f"Price for '{item_name}' updated to Rs. {iprice:.2f}."
    return False, f"Item ID '{iid}' not found."


def delete_food_item(item_id):
    """
    Deletes an item from the menu.
    Returns (True, message) or (False, error).
    """
    iid = item_id.strip().upper()
    menu = load_menu()
    target = next((item for item in menu if item["item_id"] == iid), None)

    if not target:
        return False, f"Item ID '{iid}' not found."

    updated_menu = [item for item in menu if item["item_id"] != iid]
    save_menu(updated_menu)
    return True, f"'{target['name']}' ({iid}) deleted successfully."
