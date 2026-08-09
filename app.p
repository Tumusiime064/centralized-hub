import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "hub_secure_session_key_here"

@app.route("/", methods=["GET", "POST"])
def index():
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    customer_email = session["user_email"]

    try:
        with open("licenses.json", "r") as f:
            licenses = json.load(f)
    except FileNotFoundError:
        licenses = {}

    lic_data = licenses.get(customer_email, {"status": "TRIAL", "days_left": 3})

    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
    except FileNotFoundError:
        sales = []

    try:
        with open("contacts.json", "r") as f:
            contacts = json.load(f)
    except FileNotFoundError:
        contacts = []

    try:
        with open("expenses.json", "r") as f:
            expenses = json.load(f)
    except FileNotFoundError:
        expenses = []

    currency = request.args.get("currency", "UGX")
    rate = 3700.0 if currency == "USD" else 1.0

    if request.method == "POST":
        form_type = request.form.get("form_type")
        
        if form_type == "contact":
            c_name = request.form.get("c_name")
            c_phone = request.form.get("c_phone")
            c_type = request.form.get("c_type", "Customer")
            
            if c_name:
                new_contact = {
                    "name": c_name,
                    "phone": c_phone,
                    "type": c_type
                }
                contacts.append(new_contact)
                with open("contacts.json", "w") as f:
                    json.dump(contacts, f, indent=4)
                    
        elif form_type == "expense":
            exp_desc = request.form.get("exp_desc")
            exp_amount = request.form.get("exp_amount")
            
            if exp_desc and exp_amount:
                val = float(exp_amount) * rate if currency == "USD" else float(exp_amount)
                new_expense = {
                    "desc": exp_desc,
                    "amount": val,
                    "date": datetime.now().strftime("%Y-%m-%d")
                }
                expenses.append(new_expense)
                with open("expenses.json", "w") as f:
                    json.dump(expenses, f, indent=4)
        else:
            product_name = request.form.get("name")
            product_code = request.form.get("code")
            cost_price = request.form.get("cost")
            selling_price = request.form.get("sell")
            quantity = request.form.get("qty", 1)
            min_stock = request.form.get("min_stock", 5)
            tax_rate = request.form.get("tax_rate", 0)
            
            if product_name and selling_price:
                qty_val = int(quantity) if quantity and int(quantity) > 0 else 1
                min_val = int(min_stock) if min_stock and int(min_stock) >= 0 else 5
                tax_val = float(tax_rate) if tax_rate else 0.0
                
                cost_val = (float(cost_price) * rate) if cost_price else 0.0
                base_sell = float(selling_price) * rate
                
                unit_tax = base_sell * (tax_val / 100.0)
                sell_with_tax = base_sell + unit_tax
                
                new_sale = {
                    "name": product_name,
                    "code": product_code,
                    "cost": cost_val,
                    "sell": base_sell,
                    "sell_with_tax": sell_with_tax,
                    "qty": qty_val,
                    "min_stock": min_val,
                    "tax_rate": tax_val,
                    "total_cost": cost_val * qty_val,
                    "total_sell": sell_with_tax * qty_val,
                    "date": datetime.now().strftime("%Y-%m-%d")
                }
                sales.append(new_sale)
                
                with open("sales.json", "w") as f:
                    json.dump(sales, f, indent=4)
        
        return redirect(url_for("index", currency=currency))

    raw_revenue = sum(float(s.get("total_sell", float(s.get("sell_with_tax", s.get("sell", 0))) * int(s.get("qty", 1)))) for s in sales)
    raw_cost = sum(float(s.get("total_cost", float(s.get("cost", 0)) * int(s.get("qty", 1)))) for s in sales)
    raw_expenses = sum(float(e.get("amount", 0)) for e in expenses)
    raw_net = raw_revenue - raw_cost - raw_expenses
    profit_margin = round((raw_net / raw_revenue * 100), 1) if raw_revenue > 0 else 0.0

    today_str = datetime.now().strftime("%Y-%m-%d")
    raw_daily = sum(float(s.get("total_sell", float(s.get("sell_with_tax", s.get("sell", 0))) * int(s.get("qty", 1)))) for s in sales if s.get("date") == today_str)

    display_sales = []
    for s in sales:
        ds = s.copy()
        cost_val = float(s.get('cost', 0))
        sell_val = float(s.get('sell', 0))
        sell_tax_val = float(s.get('sell_with_tax', sell_val))
        qty_val = int(s.get('qty', 1))
        min_val = int(s.get('min_stock', 5))
        
        ds['cost'] = round(cost_val / rate, 2)
        ds['sell'] = round(sell_val / rate, 2)
        ds['sell_with_tax'] = round(sell_tax_val / rate, 2)
        ds['qty'] = qty_val
        ds['min_stock'] = min_val
        ds['total_sell'] = round(float(s.get('total_sell', sell_tax_val * qty_val)) / rate, 2)
        display_sales.append(ds)

    display_expenses = []
    for e in expenses:
        de = e.copy()
        de['amount'] = round(float(e['amount']) / rate, 2)
        display_expenses.append(de)

    profits_data = {
        "revenue": round(raw_revenue / rate, 2),
        "cost": round(raw_cost / rate, 2),
        "expenses": round(raw_expenses / rate, 2),
        "profit": round(raw_net / rate, 2),
        "margin": profit_margin,
        "daily_revenue": round(raw_daily / rate, 2),
        "total_items": len(sales),
        "currency": currency
    }

    return render_template("index.html", lic=lic_data, sales=display_sales, contacts=contacts, expenses=display_expenses, profits=profits_data, user_email=customer_email)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        
        try:
            with open("users.json", "r") as f:
                users = json.load(f)
        except FileNotFoundError:
            users = {}
            
        if email in users and users[email] == password:
            session["user_email"] = email
            return redirect(url_for("index"))
        else:
            return "Invalid email or password. <a href='/login'>Try again</a>", 401
            
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        
        if not email or not password:
            return "Email and password are required", 400
            
        try:
            with open("users.json", "r") as f:
                users = json.load(f)
        except FileNotFoundError:
            users = {}
            
        if email in users:
            return "User already exists. <a href='/login'>Login here</a>", 400
            
        users[email] = password
        with open("users.json", "w") as f:
            json.dump(users, f, indent=4)
            
        session["user_email"] = email
        return redirect(url_for("index"))
        
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user_email", None)
    return redirect(url_for("login"))

@app.route("/admin", methods=["GET", "POST"])
def admin_dashboard():
    admin_key = request.args.get("key", "")
    if request.method == "POST":
        entered_key = request.form.get("admin_key")
        if entered_key == "admin123":
            return redirect(url_for("admin_dashboard", key="authenticated"))
        else:
            return "Invalid Admin Passcode", 403

    if admin_key != "authenticated":
        return '''
        <div style="max-width: 400px; margin: 50px auto; font-family: Arial, sans-serif; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
            <h2 style="color: #007bff; text-align: center;">Admin Portal Login</h2>
            <form method="POST">
                <label>Admin Passcode:</label>
                <input type="password" name="admin_key" required style="width: 100%; padding: 10px; margin-top: 5px; margin-bottom: 15px; box-sizing: border-box;">
                <button type="submit" style="width: 100%; padding: 10px; background-color: #007bff; color: white; border: none; border-radius: 4px; font-weight: bold; cursor: pointer;">Login to Admin Hub</button>
            </form>
        </div>
        '''

    try:
        with open("licenses.json", "r") as f:
            licenses = json.load(f)
    except FileNotFoundError:
        licenses = {}

    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
    except FileNotFoundError:
        sales = []

    try:
        with open("contacts.json", "r") as f:
            contacts = json.load(f)
    except FileNotFoundError:
        contacts = []

    total_system_revenue = sum(float(s.get("total_sell", float(s.get("sell_with_tax", s.get("sell", 0))) * int(s.get("qty", 1)))) for s in sales)
    active_subscriptions = sum(1 for email, data in licenses.items() if data.get("status") == "Active")

    admin_data = {
        "total_users": len(licenses),
        "active_subs": active_subscriptions,
        "total_revenue": total_system_revenue,
        "total_sales_count": len(sales),
        "total_contacts": len(contacts)
    }

    return render_template("admin.html", admin=admin_data, licenses=licenses, sales=sales)

@app.route("/verify-payment", methods=["POST"])
def verify_payment():
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    tid = request.form.get("tid")
    customer_email = session["user_email"]
    
    if not tid:
        return "Transaction ID is required", 400

    try:
        with open("licenses.json", "r") as f:
            licenses = json.load(f)
    except FileNotFoundError:
        licenses = {}

    licenses[customer_email] = {
        "status": "Active",
        "plan": "Verified Plan",
        "tid": tid
    }

    with open("licenses.json", "w") as f:
        json.dump(licenses, f, indent=4)

    return redirect(url_for("index"))

@app.route("/delete-sale/<int:index>", methods=["POST"])
def delete_sale(index):
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
    except FileNotFoundError:
        sales = []

    if 0 <= index < len(sales):
        sales.pop(index)
        with open("sales.json", "w") as f:
            json.dump(sales, f, indent=4)

    return redirect(url_for("index"))

@app.route("/delete-contact/<int:index>", methods=["POST"])
def delete_contact(index):
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    try:
        with open("contacts.json", "r") as f:
            contacts = json.load(f)
    except FileNotFoundError:
        contacts = []

    if 0 <= index < len(contacts):
        contacts.pop(index)
        with open("contacts.json", "w") as f:
            json.dump(contacts, f, indent=4)

    return redirect(url_for("index"))

@app.route("/delete-expense/<int:index>", methods=["POST"])
def delete_expense(index):
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    try:
        with open("expenses.json", "r") as f:
            expenses = json.load(f)
    except FileNotFoundError:
        expenses = []

    if 0 <= index < len(expenses):
        expenses.pop(index)
        with open("expenses.json", "w") as f:
            json.dump(expenses, f, indent=4)

    return redirect(url_for("index"))

@app.route("/restock-item/<int:index>", methods=["POST"])
def restock_item(index):
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    currency = request.args.get("currency", "UGX")

    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
    except FileNotFoundError:
        sales = []

    if 0 <= index < len(sales):
        add_qty = int(request.form.get("add_qty", 10))
        current_qty = int(sales[index].get("qty", 1))
        new_qty = current_qty + add_qty
        
        sales[index]["qty"] = new_qty
        
        sell_tax_val = float(sales[index].get("sell_with_tax", sales[index].get("sell", 0)))
        cost_val = float(sales[index].get("cost", 0))
        sales[index]["total_sell"] = sell_tax_val * new_qty
        sales[index]["total_cost"] = cost_val * new_qty

        with open("sales.json", "w") as f:
            json.dump(sales, f, indent=4)

    return redirect(url_for("index", currency=currency))

@app.route("/backup-data", methods=["GET"])
def backup_data():
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    backup = {}
    for filename in ["sales.json", "contacts.json", "expenses.json", "licenses.json", "users.json"]:
        try:
            with open(filename, "r") as f:
                backup[filename] = json.load(f)
        except FileNotFoundError:
            backup[filename] = []

    backup_json = json.dumps(backup, indent=4)
    return app.response_class(
        backup_json,
        mimetype="application/json",
        headers={"Content-Disposition": "attachment;filename=hub_backup.json"}
    )

@app.route("/restore-data", methods=["POST"])
def restore_data():
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    currency = request.args.get("currency", "UGX")
    
    file = request.files.get("backup_file")
    if file:
        try:
            backup_payload = json.load(file)
            for filename in ["sales.json", "contacts.json", "expenses.json", "licenses.json", "users.json"]:
                if filename in backup_payload:
                    with open(filename, "w") as f:
                        json.dump(backup_payload[filename], f, indent=4)
        except Exception as e:
            return f"Invalid backup file: {e}", 400

    return redirect(url_for("index", currency=currency))

@app.route("/receipt/<int:index>", methods=["GET"])
def view_receipt(index):
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    currency = request.args.get("currency", "UGX")
    rate = 3700.0 if currency == "USD" else 1.0

    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
    except FileNotFoundError:
        sales = []

    if 0 <= index < len(sales):
        item = sales[index].copy()
        item['sell'] = round(float(item.get('sell_with_tax', item['sell'])) / rate, 2)
        item['total_sell'] = round(float(item.get('total_sell', float(item['sell']) * int(item.get('qty', 1)))) / rate, 2)
        return render_template("receipt.html", item=item, index=index, currency=currency)
    
    return "Receipt not found", 404

@app.route("/export-sales", methods=["GET"])
def export_sales():
    if "user_email" not in session:
        return redirect(url_for("login"))
        
    currency = request.args.get("currency", "UGX")
    rate = 3700.0 if currency == "USD" else 1.0

    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
    except FileNotFoundError:
        sales = []
    try:
        with open("expenses.json", "r") as f:
            expenses = json.load(f)
    except FileNotFoundError:
        expenses = []

    total_revenue = sum(float(s.get("total_sell", float(s.get("sell_with_tax", s.get("sell", 0))) * int(s.get("qty", 1)))) for s in sales) / rate
    total_cost = sum(float(s.get("total_cost", float(s.get("cost", 0)) * int(s.get("qty", 1)))) for s in sales) / rate
    total_expenses = sum(float(e.get("amount", 0)) for e in expenses) / rate
    net_profit = total_revenue - total_cost - total_expenses
    margin = round((net_profit / total_revenue * 100), 1) if total_revenue > 0 else 0.0

    report_content = f"--- HUB SALES & PROFIT REPORT ({currency}) ---\n\n"
    for idx, s in enumerate(sales, 1):
        qty = int(s.get('qty', 1))
        t_sell = round(float(s.get('total_sell', float(s.get('sell_with_tax', s.get('sell', 0))) * qty)) / rate, 2)
        tax_pct = s.get('tax_rate', 0)
        report_content += f"{idx}. Product: {s.get('name')} | Qty: {qty} | Tax: {tax_pct}% | Total: {t_sell} {currency}\n"
    
    report_content += f"\n--- OPERATIONAL EXPENSES ---\n"
    for idx, e in enumerate(expenses, 1):
        amt = round(float(e.get('amount', 0)) / rate, 2)
        report_content += f"{idx}. Desc: {e.get('desc')} | Amount: {amt} {currency}\n"

    report_content += f"\n---------------------------------\n"
    report_content += f"Total Revenue: {total_revenue} {currency}\n"
    report_content += f"Total Cost: {total_cost} {currency}\n"
    report_content += f"Total Expenses: {total_expenses} {currency}\n"
    report_content += f"Net Profit: {net_profit} {currency}\n"
    report_content += f"Profit Margin: {margin}%\n"

    return app.response_class(
        report_content,
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment;filename=sales_report_{currency}.txt"}
    )

@app.route("/chat", methods=["POST"])
def chat():
    if "user_email" not in session:
        return jsonify({"reply": "Please log in first."}), 401
        
    user_message = request.json.get("message", "").strip()
    msg_lower = user_message.lower()
    
    if not user_message:
        return jsonify({"reply": "Please provide a message."}), 400

    if any(w in msg_lower for w in ["subscribe", "subscription", "plan", "pay", "how much", "cost", "price", "ugx", "mtn", "airtel"]):
        ai_reply = "Our hub subscription plans are 5,000 UGX for Monthly access and 50,000 UGX for Yearly access. You can pay securely via MTN Mobile Money (0794564787) or Airtel Mobile Money (0757238757), then submit your Transaction ID below to instantly activate your account!"
    elif any(w in msg_lower for w in ["admin", "dashboard", "control", "panel"]):
        ai_reply = "You can access the separate Admin Control Panel by navigating to /admin and logging in with your secure passcode."
    elif any(w in msg_lower for w in ["tax", "vat", "gst", "percent"]):
        ai_reply = "You can include a tax or VAT percentage (such as standard 18% VAT) directly when recording items. The hub automatically computes the tax and includes it in your totals and reports!"
    elif any(w in msg_lower for w in ["backup", "restore", "json", "file", "save"]):
        ai_reply = "You can download full database backups as a JSON file or restore your records safely anytime using the Data Backup & Restore section on your dashboard!"
    elif any(w in msg_lower for w in ["restock", "inventory", "stock", "currency", "usd", "dollar", "switch", "profit", "sales", "revenue", "analytics"]):
        ai_reply = "You can instantly restock low inventory items with a single tap, switch between currencies, include tax percentages, track expenses, view graphical analytics, and analyze profit margins directly from your hub dashboard!"
    elif any(w in msg_lower for w in ["barcode", "scan", "camera", "code"]):
        ai_reply = "You can tap the 'Live Scan' button on your dashboard to activate your camera and scan product barcodes directly into the form fields."
    elif any(w in msg_lower for w in ["hello", "hi", "hey", "start", "help", "who are you"]):
        ai_reply = "Hello! I am your Hub Assistant AI. I'm here to help you manage your sales records, check profit margins, track tax/VAT, handle backups, and navigate the platform. What would you like to do today?"
    else:
        ai_reply = f"That's a great question regarding '{user_message}'. As your Hub Assistant, I can help you record items with tax, restock inventory, handle backups, and generate reports."

    return jsonify({"reply": ai_reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
