"""
order.py - Order Processing Module for Canteen Web Application.
Handles order lifecycle: creation, price calculation, status management, and persistence.
"""

import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORDERS_FILE = os.path.join(BASE_DIR, "data", "orders.txt")


def load_orders():
    """Reads all orders from data/orders.txt."""
    orders = []
    if not os.path.exists(ORDERS_FILE):
        return orders

    with open(ORDERS_FILE, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) >= 6:
                try:
                    orders.append({
                        "order_id": parts[0].strip(),
                        "student_id": parts[1].strip(),
                        "items_summary": parts[2].strip(),
                        "total_price": float(parts[3].strip()),
                        "status": parts[4].strip(),
                        "timestamp": parts[5].strip()
                    })
                except ValueError:
                    continue
    return orders


def save_orders(orders):
    """Persists all orders back to data/orders.txt."""
    with open(ORDERS_FILE, "w", encoding="utf-8-sig") as f:
        for o in orders:
            line = f"{o['order_id']}|{o['student_id']}|{o['items_summary']}|{o['total_price']:.2f}|{o['status']}|{o['timestamp']}\n"
            f.write(line)


def calculate_total_price(cart_items):
    """Calculates total price from cart items (list of dicts with 'price' and 'qty')."""
    return sum(float(item["price"]) * int(item["qty"]) for item in cart_items)


def generate_order_id():
    """Generates next sequential Order ID (e.g., ORD1001, ORD1002)."""
    orders = load_orders()
    if not orders:
        return "ORD1001"

    max_num = 1000
    for o in orders:
        oid = o.get("order_id", "")
        if oid.startswith("ORD") and oid[3:].isdigit():
            num = int(oid[3:])
            if num > max_num:
                max_num = num
    return f"ORD{max_num + 1}"


def create_order(student_id, cart_items):
    """
    Creates and stores a new order from cart items.
    cart_items format: [{'item_id': '...', 'name': '...', 'price': float, 'qty': int}, ...]
    """
    if not cart_items:
        return None

    order_id = generate_order_id()
    total_price = calculate_total_price(cart_items)
    items_summary = ", ".join(f"{item['name']} x {item['qty']}" for item in cart_items)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status = "Pending"

    new_order = {
        "order_id": order_id,
        "student_id": student_id.upper(),
        "items_summary": items_summary,
        "total_price": total_price,
        "status": status,
        "timestamp": timestamp
    }

    orders = load_orders()
    orders.append(new_order)
    save_orders(orders)
    return new_order


def get_student_orders(student_id):
    """Retrieves all orders for a specific student, sorted by newest first."""
    orders = load_orders()
    student_orders = [o for o in orders if o["student_id"].upper() == student_id.upper()]
    return list(reversed(student_orders))


def get_all_orders():
    """Retrieves all orders in the system, newest first."""
    orders = load_orders()
    return list(reversed(orders))


def change_order_status(order_id, new_status):
    """
    Updates the status of an existing order.
    Returns (True, message) or (False, error).
    """
    orders = load_orders()
    found = False
    for o in orders:
        if o["order_id"].upper() == order_id.upper():
            o["status"] = new_status
            found = True
            break

    if found:
        save_orders(orders)
        return True, f"Order {order_id.upper()} status updated to '{new_status}'."
    return False, f"Order ID '{order_id}' was not found."


def cancel_order(order_id, student_id):
    """
    Cancels an order if it belongs to student_id and is in 'Pending' status.
    Returns (True, message) or (False, error).
    """
    orders = load_orders()
    for o in orders:
        if o["order_id"].upper() == order_id.upper():
            if o["student_id"].upper() != student_id.upper():
                return False, "You cannot cancel an order that belongs to another student."
            if o["status"].lower() == "cancelled":
                return False, "This order is already cancelled."
            if o["status"].lower() != "pending":
                return False, f"Cannot cancel order. Current status is '{o['status']}' (only Pending orders can be cancelled)."
            
            o["status"] = "Cancelled"
            save_orders(orders)
            return True, f"Order {order_id.upper()} has been successfully cancelled."

    return False, f"Order ID '{order_id}' was not found in your orders."
