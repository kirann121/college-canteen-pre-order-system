"""
test_web_app.py - Automated verification tests for Canteen Web Application.
Tests Flask endpoints, session authentication, cart checkout, and admin actions.
"""

import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from app import app
import order
import student
import admin
import payment

def run_tests():
    print(">>> Starting automated verification of Canteen Web Application...")
    app.config["TESTING"] = True
    client = app.test_client()

    # 1. Test Home page
    res = client.get("/")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    assert b"Good food." in res.data
    print("[PASS] GET / (Home page rendered successfully)")

    # 2. Test Menu page
    res = client.get("/menu")
    assert res.status_code == 200
    assert b"Today&#39;s Canteen Menu" in res.data or b"Today's Canteen Menu" in res.data
    assert b"Veg Samosa" in res.data
    print("[PASS] GET /menu (Menu page rendered with active food catalog)")

    # 3. Test Student Login (Success & Failure)
    res = client.post("/login", data={"login_type": "student", "student_id": "S101", "password": "pass123"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"Welcome back, Rahul Sharma" in res.data
    print("[PASS] POST /login (Student authentication verified)")

    # 4. Test Student Self-Registration
    res = client.post("/register", data={"student_id": "S999", "name": "Test User", "password": "pass999"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"Registration successful" in res.data
    # Clean up test user
    students = student.load_students()
    if "S999" in students:
        del students["S999"]
        with open(student.STUDENTS_FILE, "w", encoding="utf-8") as f:
            for sid, data in students.items():
                f.write(f"{sid}|{data['name']}|{data['password']}\n")
    print("[PASS] POST /register (Student self-registration verified)")

    # 5. Test dummy payment checkout flow
    with client.session_transaction() as sess:
        sess["role"] = "student"
        sess["student_id"] = "S101"
        sess["user_name"] = "Rahul Sharma"

    cart_payload = json.dumps([
        {"item_id": "M101", "name": "Veg Samosa (2 pcs)", "price": 9999.0, "qty": 2},
        {"item_id": "M104", "name": "Cold Coffee", "price": 1.0, "qty": 1}
    ])
    # Server must ignore client-supplied prices and use menu prices.
    res = client.post("/checkout", data={"cart_data": cart_payload})
    assert res.status_code == 200
    assert b"Dummy Payment" in res.data
    assert b"ORDER_" in res.data
    print("[PASS] POST /checkout (dummy payment page rendered)")

    with client.session_transaction() as sess:
        pending = sess["pending_payment"]
        order_id = pending["gateway_order_id"]

    suffix = order_id.replace("ORDER_", "")
    res = client.post("/payment/verify", json={
        "dummy_payment_id": "DUMMY_PAY_" + suffix,
        "order_id": order_id,
        "dummy_signature": "DUMMY_SIGNATURE"
    })
    assert res.status_code == 200
    assert res.json["success"] is True
    assert res.json["order_id"].startswith("ORD")
    print("[PASS] POST /payment/verify (dummy payment verified and canteen order created)")

    # 6. Test My Orders view
    res = client.get("/my-orders")
    assert res.status_code == 200
    assert b"ORD" in res.data
    print("[PASS] GET /my-orders (Order history listed correctly)")

    # 7. Test Admin Login
    with client.session_transaction() as sess:
        sess.clear()

    res = client.post("/login", data={"login_type": "admin", "username": "admin", "password": "admin123"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"Welcome to Admin Dashboard" in res.data
    print("[PASS] POST /login (Admin authentication verified)")

    # 8. Test Admin Menu CRUD: Add item, update price, delete item
    with client.session_transaction() as sess:
        sess["role"] = "admin"
        sess["user_name"] = "Administrator"

    # Add Item
    res = client.post("/admin/menu/add", data={"item_id": "M999", "name": "Web Test Item", "price": "55.0"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"Web Test Item" in res.data
    print("[PASS] POST /admin/menu/add (Admin successfully added food item)")

    # Update Price
    res = client.post("/admin/menu/update", data={"item_id": "M999", "price": "65.0"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"updated to Rs. 65.00" in res.data
    print("[PASS] POST /admin/menu/update (Admin updated item price)")

    # Delete Item
    res = client.post("/admin/menu/delete/M999", follow_redirects=True)
    assert res.status_code == 200
    assert b"deleted successfully" in res.data
    print("[PASS] POST /admin/menu/delete/M999 (Admin deleted food item)")

    # 9. Test Admin Update Order Status
    orders = order.get_all_orders()
    assert len(orders) > 0
    latest_order_id = orders[0]["order_id"]
    res = client.post("/admin/orders/update-status", data={"order_id": latest_order_id, "new_status": "Ready for Pickup"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"Ready for Pickup" in res.data and b"status updated" in res.data
    print(f"[PASS] POST /admin/orders/update-status (Status of {latest_order_id} updated)")

    print("\n>>> ALL WEB APPLICATION TESTS PASSED SUCCESSFULLY! <<<\n")

if __name__ == "__main__":
    run_tests()
