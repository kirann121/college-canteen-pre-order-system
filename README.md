# College Canteen Pre-Order System (Flask Web Application)

A modern, responsive, and beginner-friendly web application for college canteens. Built with **Python Flask**, **Jinja2 HTML Templates**, and **Vanilla CSS/JS** without requiring heavy frontend frameworks or database engines.

---

## 📁 Project Structure

```text
canteen_web/
│
├── app.py                  # Main Flask application with routes and session handling
├── student.py              # Student module (auth, registration, menu queries)
├── admin.py                # Admin module (menu management CRUD, credentials)
├── order.py                # Order engine (create, calculate total, track status)
├── test_web_app.py         # Automated test suite using Flask test client
├── README.md               # Setup and usage guide
├── data/
│   ├── students.txt        # Stored student credentials
│   ├── menu.txt            # Food catalog and prices
│   └── orders.txt          # Persistent order history with live status
├── static/
│   ├── css/
│   │   └── style.css       # Clean, modern stylesheet with badges and responsive cards
│   └── js/
│       └── app.js          # Interactive cart with real-time bill calculation
└── templates/
    ├── base.html           # Master layout with navigation and alerts
    ├── index.html          # Landing homepage
    ├── login.html          # Unified Student & Admin login tabs
    ├── register.html       # Student self-registration
    ├── menu.html           # Menu catalog with live cart drawer
    ├── my_orders.html      # Student personal order tracking
    ├── admin_menu.html     # Admin menu management (add, edit price, delete)
    └── admin_orders.html   # Admin live order fulfillment board
```

---

## 🔑 Default Credentials

### Administrator:
- **Username:** `admin`
- **Password:** `admin123`

### Pre-Registered Students:
| Student ID | Student Name   | Password  |
|------------|----------------|-----------|
| `S101`     | Rahul Sharma   | `pass123` |
| `S102`     | Ananya Patel   | `pass123` |
| `S103`     | Karan Verma    | `pass123` |

*(Students can also self-register with any new Student ID on the Register page).*

---

## 🚀 How to Run in VS Code

1. **Install Flask** (if not already installed):
   ```bash
   pip install flask
   ```

2. **Open the Project in VS Code**:
   - In VS Code: `File` -> `Open Folder...` -> Select `canteen_web`.

3. **Start the Web Server**:
   - Open `app.py`.
   - Run the file or open the terminal (`Ctrl + ~`) and type:
     ```bash
     python app.py
     ```

4. **Access the Web App in Your Browser**:
   - Open your browser and navigate to:
     ```text
     http://127.0.0.1:5000
     ```

---

## 🌟 Key Features

1. **Dual Role Access Control**:
   - **Student Portal**: View menu, live multi-item cart, instant bill calculation, place pre-orders, track status, and cancel pending orders.
   - **Admin Portal**: Add food items, update prices inline, delete items, view all orders, filter by status, and transition orders through fulfillment stages (`Pending` ➔ `Preparing` ➔ `Ready for Pickup` ➔ `Completed` / `Cancelled`).

2. **Interactive Cart**:
   - Add items to the cart directly from menu cards.
   - Adjust quantities using `+` and `-` buttons with live subtotal updates.
   - Persistent within session storage.

3. **Text-File Persistence**:
   - All data is saved cleanly in `data/students.txt`, `data/menu.txt`, and `data/orders.txt` with pipe (`|`) delimiters.
   - Zero complex database configurations required.


## 🧪 Dummy Payment Gateway

The student checkout uses a **local dummy payment flow** for project demonstrations. It does not connect to Razorpay, banks, cards, UPI, or any other real payment service. No payment credentials are required and no real money is charged.

### Payment flow

`Student Cart → Flask validates prices → Dummy Payment Page → Simulate Successful Payment → Verify Dummy Payment → Canteen Order`

On the payment page, click **Simulate Successful Payment**. The application creates a dummy payment ID, verifies it on the server, and then creates the canteen order.

### Running the project

Install Flask:
```bash
pip install -r requirements.txt
```

Then start the application:
```bash
python app.py
```

Open:
```text
http://127.0.0.1:5000
```

No Razorpay account, API key, card number, UPI ID, or bank details are needed.

## 🎨 Updated Home Page

The home page has been redesigned with:
- Modern hero section and call-to-action buttons
- Food-themed visual cards
- Three-step ordering strip
- Feature cards for cart, payment, and order tracking
- Responsive mobile layout
- Updated demo payment/checkout styling
