"""
app.py - Main Flask Application for College Canteen Pre-Order System.
Handles routes, session authentication, flash notifications, and web views.
"""

from functools import wraps
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

import student
import admin
import order
import payment

app = Flask(__name__)
app.secret_key = "college_canteen_super_secret_key_2026"


# ==========================================
# Authentication Decorators
# ==========================================
def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("role") != "student":
            flash("Please log in as a student to access this page.", "warning")
            return redirect(url_for("login", tab="student"))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Admin access required. Please log in as administrator.", "warning")
            return redirect(url_for("login", tab="admin"))
        return f(*args, **kwargs)
    return decorated_function


# ==========================================
# General & Auth Routes
# ==========================================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    active_tab = request.args.get("tab", "student")
    if request.method == "POST":
        login_type = request.form.get("login_type", "student")
        active_tab = login_type

        if login_type == "student":
            student_id = request.form.get("student_id", "").strip()
            password = request.form.get("password", "").strip()
            student_info = student.verify_student_login(student_id, password)

            if student_info:
                session.clear()
                session["role"] = "student"
                session["student_id"] = student_info["id"]
                session["user_name"] = student_info["name"]
                flash(f"Welcome back, {student_info['name']}!", "success")
                return redirect(url_for("menu"))
            else:
                flash("Invalid Student ID or Password.", "danger")

        elif login_type == "admin":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()

            if admin.verify_admin_login(username, password):
                session.clear()
                session["role"] = "admin"
                session["user_name"] = "Administrator"
                flash("Welcome to Admin Dashboard!", "success")
                return redirect(url_for("admin_orders"))
            else:
                flash("Invalid Admin username or password.", "danger")

    return render_template("login.html", active_tab=active_tab)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "").strip()

        success, message = student.register_student(student_id, name, password)
        if success:
            flash(message + " Please log in.", "success")
            return redirect(url_for("login", tab="student"))
        else:
            flash(message, "danger")

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("index"))


# ==========================================
# Student Routes
# ==========================================
@app.route("/menu")
def menu():
    menu_items = student.get_menu()
    return render_template("menu.html", menu=menu_items)


@app.route("/checkout", methods=["POST"])
@student_required
def checkout():
    """Validate the cart, create a local dummy payment order, and open the payment page."""
    cart_json = request.form.get("cart_data", "[]")
    try:
        cart_items = json.loads(cart_json)
    except json.JSONDecodeError:
        flash("Invalid cart data submitted.", "danger")
        return redirect(url_for("menu"))

    if not isinstance(cart_items, list) or not cart_items:
        flash("Your cart is empty! Please add items before paying.", "warning")
        return redirect(url_for("menu"))

    # Never trust prices sent by the browser. Rebuild the cart from the server menu.
    menu_by_id = {item["item_id"]: item for item in student.get_menu()}
    validated_cart = []
    for item in cart_items:
        item_id = str(item.get("item_id", "")).strip().upper()
        try:
            qty = int(item.get("qty", 0))
        except (TypeError, ValueError):
            qty = 0

        if item_id not in menu_by_id or qty < 1 or qty > 50:
            flash("One or more cart items are invalid. Please refresh the menu.", "danger")
            return redirect(url_for("menu"))

        menu_item = menu_by_id[item_id]
        validated_cart.append({
            "item_id": item_id,
            "name": menu_item["name"],
            "price": menu_item["price"],
            "qty": qty
        })

    total_price = order.calculate_total_price(validated_cart)

    # This project uses a local dummy payment gateway for demonstration.
    # No bank/card details, API keys, or real money are involved.
    try:
        gateway_order = payment.create_gateway_order(
            total_price,
            f"canteen_{session.get('student_id')}_{order.generate_order_id()}"
        )
    except Exception as exc:
        app.logger.exception("Dummy payment order creation failed")
        flash(f"Unable to start payment: {exc}", "danger")
        return redirect(url_for("menu"))

    session["pending_payment"] = {
        "gateway_order_id": gateway_order["id"],
        "cart_items": validated_cart,
        "total_price": total_price
    }

    return render_template(
        "payment.html",
        gateway_order_id=gateway_order["id"],
        amount_paise=gateway_order["amount"],
        student_name=session.get("user_name", "Student"),
        student_id=session.get("student_id", "")
    )


@app.route("/payment/verify", methods=["POST"])
@student_required
def verify_payment():
    data = request.get_json(silent=True) or request.form
    dummy_payment_id = str(data.get("dummy_payment_id", "")).strip()
    order_id = str(data.get("order_id", "")).strip()
    dummy_signature = str(data.get("dummy_signature", "")).strip()

    pending = session.get("pending_payment")
    if not pending:
        return jsonify({"success": False, "message": "Payment session expired. Please start again."}), 400

    if order_id != pending.get("gateway_order_id"):
        return jsonify({"success": False, "message": "Payment order mismatch."}), 400

    if not all([dummy_payment_id, order_id, dummy_signature]):
        return jsonify({"success": False, "message": "Incomplete payment response."}), 400

    try:
        payment.verify_payment(dummy_payment_id, order_id, dummy_signature)
    except Exception:
        app.logger.exception("Dummy payment verification failed")
        return jsonify({"success": False, "message": "Dummy payment verification failed."}), 400

    new_order = order.create_order(
        session.get("student_id"),
        pending["cart_items"]
    )
    if not new_order:
        return jsonify({
            "success": False,
            "message": "Payment was verified, but the canteen order could not be created. Contact the administrator."
        }), 500

    session.pop("pending_payment", None)
    session["last_payment"] = {
        "payment_id": dummy_payment_id,
        "order_id": new_order["order_id"],
        "amount": new_order["total_price"]
    }
    flash(
        f"Payment successful! Order {new_order['order_id']} is confirmed. "
        f"Paid online: Rs. {new_order['total_price']:.2f}",
        "success"
    )
    return jsonify({
        "success": True,
        "order_id": new_order["order_id"],
        "payment_id": dummy_payment_id
    })


@app.route("/my-orders")
@student_required
def my_orders():
    student_id = session.get("student_id")
    orders = order.get_student_orders(student_id)
    return render_template("my_orders.html", orders=orders)


@app.route("/cancel-order/<order_id>", methods=["POST"])
@student_required
def cancel_order(order_id):
    student_id = session.get("student_id")
    success, message = order.cancel_order(order_id, student_id)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("my_orders"))


# ==========================================
# Admin Routes
# ==========================================
@app.route("/admin/orders")
@admin_required
def admin_orders():
    status_filter = request.args.get("status", "All")
    all_orders = order.get_all_orders()
    if status_filter != "All":
        filtered_orders = [o for o in all_orders if o["status"].lower() == status_filter.lower()]
    else:
        filtered_orders = all_orders
    return render_template("admin_orders.html", orders=filtered_orders, active_filter=status_filter)


@app.route("/admin/orders/update-status", methods=["POST"])
@admin_required
def admin_update_status():
    order_id = request.form.get("order_id", "").strip()
    new_status = request.form.get("new_status", "").strip()

    if not order_id or not new_status:
        flash("Invalid order ID or status.", "danger")
        return redirect(url_for("admin_orders"))

    success, message = order.change_order_status(order_id, new_status)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("admin_orders"))


@app.route("/admin/menu")
@admin_required
def admin_menu():
    menu_items = admin.load_menu()
    return render_template("admin_menu.html", menu=menu_items)


@app.route("/admin/menu/add", methods=["POST"])
@admin_required
def admin_add_item():
    item_id = request.form.get("item_id", "").strip()
    name = request.form.get("name", "").strip()
    price = request.form.get("price", "").strip()

    success, message = admin.add_food_item(item_id, name, price)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("admin_menu"))


@app.route("/admin/menu/update", methods=["POST"])
@admin_required
def admin_update_price():
    item_id = request.form.get("item_id", "").strip()
    price = request.form.get("price", "").strip()

    success, message = admin.update_food_price(item_id, price)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("admin_menu"))


@app.route("/admin/menu/delete/<item_id>", methods=["POST"])
@admin_required
def admin_delete_item(item_id):
    success, message = admin.delete_food_item(item_id)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("admin_menu"))


if __name__ == "__main__":
    print("=" * 60)
    print("  COLLEGE CANTEEN PRE-ORDER WEB APPLICATION")
    print("  Server starting on: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)
