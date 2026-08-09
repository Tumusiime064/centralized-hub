from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime
import urllib.request
import urllib.parse
import json
import re

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your_secret_key_here')

# Configure database (defaults to local SQLite for testing, or cloud PostgreSQL via environment variable)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///hub.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models (Multi-Tenant Structure)
class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(120), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    code = db.Column(db.String(100))
    qty = db.Column(db.Integer, default=1)
    min_stock = db.Column(db.Integer, default=5)
    cost = db.Column(db.Float, default=0.0)
    sell = db.Column(db.Float, default=0.0)
    tax_rate = db.Column(db.Float, default=0.0)
    sell_with_tax = db.Column(db.Float, default=0.0)
    total_sell = db.Column(db.Float, default=0.0)
    date = db.Column(db.String(20), default=lambda: datetime.now().strftime('%Y-%m-%d'))

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(120), nullable=False, index=True)
    desc = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, default=0.0)
    date = db.Column(db.String(20), default=lambda: datetime.now().strftime('%Y-%m-%d'))

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(120), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(50))
    c_type = db.Column(db.String(50), default='Customer')

class Wallet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    balance = db.Column(db.Float, default=0.0)
    subscription_active = db.Column(db.Boolean, default=False)

with app.app_context():
    db.create_all()

# Multi-Language Internationalization (i18n) Dictionaries
LANGUAGES = {
    'en': {
        'title': 'Centralized Hub & Sales Tracker',
        'dashboard': '📊 Dashboard',
        'wallet': '💳 Wallet',
        'sales_pos': '🛒 Sales & POS',
        'expenses': '💸 Expenses',
        'directory': '📇 Directory',
        'backup': '💾 Backup',
        'ai_assistant': '🤖 AI Assistant',
        'currency_view': 'Currency View:',
        'revenue': 'Revenue',
        'cost': 'Cost',
        'net_profit': 'Net Profit',
        'profit_margin': 'Profit Margin',
        'todays_sales': "Today's Sales",
        'active_wallet': 'Active Wallet',
        'record_sale': 'Record New Sale / Item',
        'recorded_sales': 'Recorded Sales & Totals',
        'expense_tracker': 'Operational Expense Tracker',
        'recorded_expenses': 'Recorded Expenses',
        'directory_title': 'Customer & Supplier Directory',
        'backup_title': 'Data Backup & Restore',
        'chat_title': 'Hub Assistant Chatbot'
    },
    'sw': {
        'title': 'Kitovu cha Kati na Kifuatiliaji cha Mauzo',
        'dashboard': '📊 Dashibodi',
        'wallet': '💳 Pochi',
        'sales_pos': '🛒 Mauzo na POS',
        'expenses': '💸 Matumizi',
        'directory': '📇 Orodha',
        'backup': '💾 Hifadhi Nakala',
        'ai_assistant': '🤖 Msaidizi wa AI',
        'currency_view': 'Mtazamo wa Sarafu:',
        'revenue': 'Mapato',
        'cost': 'Gharama',
        'net_profit': 'Faida Safi',
        'profit_margin': 'Kiwango cha Faida',
        'todays_sales': 'Mauzo ya Leo',
        'active_wallet': 'Pochi Inayotumika',
        'record_sale': 'Rekodi Mauzo / Bidhaa Mpya',
        'recorded_sales': 'Mauzo na Jumla Zilizorekodiwa',
        'expense_tracker': 'Kifuatiliaji cha Matumizi ya Uendeshaji',
        'recorded_expenses': 'Matumizi Yaliyorekodiwa',
        'directory_title': 'Orodha ya Wateja na Wauzaji',
        'backup_title': 'Hifadhi Nakala na Kurejesha Data',
        'chat_title': 'Roboti Msaidizi wa Kitovu'
    },
    'fr': {
        'title': 'Hub Centralisé et Suivi des Ventes',
        'dashboard': '📊 Tableau de bord',
        'wallet': '💳 Portefeuille',
        'sales_pos': '🛒 Ventes & POS',
        'expenses': '💸 Dépenses',
        'directory': '📇 Annuaire',
        'backup': '💾 Sauvegarde',
        'ai_assistant': '🤖 Assistant IA',
        'currency_view': 'Vue de la devise:',
        'revenue': 'Revenu',
        'cost': 'Coût',
        'net_profit': 'Bénéfice Net',
        'profit_margin': 'Marge Bénéficiaire',
        'todays_sales': "Ventes d'aujourd'hui",
        'active_wallet': 'Portefeuille Actif',
        'record_sale': 'Enregistrer une nouvelle vente',
        'recorded_sales': 'Ventes Enregistrées',
        'expense_tracker': 'Suivi des Dépenses',
        'recorded_expenses': 'Dépenses Enregistrées',
        'directory_title': 'Annuaire Clients & Fournisseurs',
        'backup_title': 'Sauvegarde & Restauration',
        'chat_title': 'Assistant Virtuel'
    },
    'es': {
        'title': 'Centro Centralizado y Rastreador de Ventas',
        'dashboard': '📊 Panel',
        'wallet': '💳 Billetera',
        'sales_pos': '🛒 Ventas y POS',
        'expenses': '💸 Gastos',
        'directory': '📇 Directorio',
        'backup': '💾 Respaldo',
        'ai_assistant': '🤖 Asistente IA',
        'currency_view': 'Vista de Moneda:',
        'revenue': 'Ingresos',
        'cost': 'Costo',
        'net_profit': 'Ganancia Neta',
        'profit_margin': 'Margen de Ganancia',
        'todays_sales': 'Ventas de hoy',
        'active_wallet': 'Billetera Activa',
        'record_sale': 'Registrar Nueva Venta',
        'recorded_sales': 'Ventas Registradas',
        'expense_tracker': 'Rastreador de Gastos',
        'recorded_expenses': 'Gastos Registrados',
        'directory_title': 'Directorio de Clientes y Proveedores',
        'backup_title': 'Respaldo y Restauración de Datos',
        'chat_title': 'Asistente del Centro'
    },
    'ar': {
        'title': 'المركز الموحد لتتبع المبيعات',
        'dashboard': '📊 لوحة التحكم',
        'wallet': '💳 المحفظة',
        'sales_pos': '🛒 المبيعات',
        'expenses': '💸 المصروفات',
        'directory': '📇 الدليل',
        'backup': '💾 النسخ الاحتياطي',
        'ai_assistant': '🤖 مساعد الذكاء الاصطناعي',
        'currency_view': 'عرض العملة:',
        'revenue': 'الإيرادات',
        'cost': 'التكلفة',
        'net_profit': 'صافي الربح',
        'profit_margin': 'هامش الربح',
        'todays_sales': 'مبيعات اليوم',
        'active_wallet': 'المحفظة النشطة',
        'record_sale': 'تسجيل مبيعات جديدة',
        'recorded_sales': 'المبيعات المسجلة',
        'expense_tracker': 'تتبع المصروفات التشغيلية',
        'recorded_expenses': 'المصروفات المسجلة',
        'directory_title': 'دليل العملاء والموردين',
        'backup_title': 'النسخ الاحتياطي والاستعادة',
        'chat_title': 'مساعد المركز'
    },
    'zh': {
        'title': '集中式业务与销售跟踪中心',
        'dashboard': '📊 仪表盘',
        'wallet': '💳 钱包',
        'sales_pos': '🛒 销售与POS',
        'expenses': '💸 费用',
        'directory': '📇 通讯录',
        'backup': '💾 备份',
        'ai_assistant': '🤖 AI 助手',
        'currency_view': '货币视图:',
        'revenue': '收入',
        'cost': '成本',
        'net_profit': '净利润',
        'profit_margin': '利润率',
        'todays_sales': '今日销售额',
        'active_wallet': '活动钱包',
        'record_sale': '记录新销售/商品',
        'recorded_sales': '已记录销售与总计',
        'expense_tracker': '运营费用跟踪器',
        'recorded_expenses': '已记录费用',
        'directory_title': '客户与供应商通讯录',
        'backup_title': '数据备份与恢复',
        'chat_title': '中心AI助手'
    }
}

def get_exchange_rate(base_currency, target_currency):
    if base_currency == target_currency:
        return 1.0
    try:
        url = f"https://open.er-api.com/v6/latest/{base_currency}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode('utf-8'))
            rates = data.get('rates', {})
            return rates.get(target_currency, 1.0)
    except Exception:
        fallbacks = {'USD': 0.00027, 'EUR': 0.00025, 'GBP': 0.00021, 'KES': 0.035, 'NGN': 0.40, 'UGX': 1.0}
        if base_currency == 'UGX':
            return fallbacks.get(target_currency, 0.00027)
        return 1.0

def search_web(query):
    try:
        url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            html_content = response.read().decode('utf-8')
            
        snippets = re.findall(r'<a class="result__snippet[^>]*>(.*?)</a>', html_content)
        if not snippets:
            snippets = re.findall(r'class="result__snippet[^"]*">(.*?)</div>', html_content, re.DOTALL)
            
        clean_snippets = [re.sub(r'<.*?>', '', s).strip() for s in snippets[:3]]
        if clean_snippets:
            return "\n\n".join([f"• {s}" for s in clean_snippets if len(s) > 10])
        return "No direct live web results found."
    except Exception as e:
        return "Could not fetch live web search results right now."

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        if email:
            session['user_email'] = email
            wallet = Wallet.query.filter_by(user_email=email).first()
            if not wallet:
                db.session.add(Wallet(user_email=email, balance=0.0, subscription_active=False))
                db.session.commit()
            return redirect(url_for('index'))
    return '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Login - Cloud Hub</title>
        <link rel="manifest" href="/static/manifest.json">
        <meta name="theme-color" content="#007bff">
        <style>
            body { font-family: Arial, sans-serif; background-color: #f8f9fa; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
            .login-box { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 100%; max-width: 400px; text-align: center; }
            input, button { width: 100%; padding: 12px; margin-top: 10px; margin-bottom: 15px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
            button { background-color: #007bff; color: white; border: none; font-weight: bold; cursor: pointer; }
            button:hover { background-color: #0056b3; }
        </style>
    </head>
    <body>
        <div class="login-box">
            <h2>Cloud Hub Login</h2>
            <form method="POST">
                <input type="email" name="email" required placeholder="Enter your email address">
                <button type="submit">Access Hub</button>
            </form>
        </div>
    </body>
    </html>
    '''

@app.route('/logout')
def logout():
    session.pop('user_email', None)
    return redirect(url_for('login'))

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    
    user_email = session['user_email']
    target_currency = request.args.get('currency', 'UGX')
    lang = request.args.get('lang', 'en')
    t = LANGUAGES.get(lang, LANGUAGES['en'])
    
    wallet = Wallet.query.filter_by(user_email=user_email).first()
    if not wallet:
        wallet = Wallet(user_email=user_email, balance=0.0)
        db.session.add(wallet)
        db.session.commit()

    if request.method == 'POST':
        form_type = request.form.get('form_type')
        
        if form_type == 'expense':
            desc = request.form.get('exp_desc')
            amount = float(request.form.get('exp_amount', 0))
            new_exp = Expense(user_email=user_email, desc=desc, amount=amount)
            db.session.add(new_exp)
            db.session.commit()
            
        elif form_type == 'contact':
            c_name = request.form.get('c_name')
            c_phone = request.form.get('c_phone')
            c_type = request.form.get('c_type')
            new_contact = Contact(user_email=user_email, name=c_name, phone=c_phone, c_type=c_type)
            db.session.add(new_contact)
            db.session.commit()

        elif form_type == 'wallet':
            action = request.form.get('wallet_action')
            amount = float(request.form.get('wallet_amount', 0))
            if action in ['deposit', 'save']:
                wallet.balance += amount
            elif action in ['withdraw', 'send_bank', 'send_money']:
                if amount <= wallet.balance:
                    wallet.balance -= amount
            db.session.commit()
            
        else:
            name = request.form.get('name')
            code = request.form.get('code', '')
            qty = int(request.form.get('qty', 1))
            min_stock = int(request.form.get('min_stock', 5))
            cost = float(request.form.get('cost', 0))
            sell = float(request.form.get('sell', 0))
            tax_rate = float(request.form.get('tax_rate', 0))
            
            sell_with_tax = sell * (1 + (tax_rate / 100.0))
            total_sell = sell_with_tax * qty
            
            new_sale = Sale(
                user_email=user_email, name=name, code=code, qty=qty,
                min_stock=min_stock, cost=cost, sell=sell, tax_rate=tax_rate,
                sell_with_tax=round(sell_with_tax, 2), total_sell=round(total_sell, 2)
            )
            db.session.add(new_sale)
            db.session.commit()
            
        return redirect(url_for('index', currency=target_currency, lang=lang))

    sales = Sale.query.filter_by(user_email=user_email).all()
    expenses = Expense.query.filter_by(user_email=user_email).all()
    contacts = Contact.query.filter_by(user_email=user_email).all()
    
    total_revenue_ugx = sum(s.total_sell for s in sales)
    total_cost_ugx = sum(s.cost * s.qty for s in sales)
    total_expenses_ugx = sum(e.amount for e in expenses)
    net_profit_ugx = total_revenue_ugx - total_cost_ugx - total_expenses_ugx
    
    profit_margin = round((net_profit_ugx / total_revenue_ugx * 100), 1) if total_revenue_ugx > 0 else 0.0
    
    today_str = datetime.now().strftime('%Y-%m-%d')
    daily_revenue_ugx = sum(s.total_sell for s in sales if s.date == today_str)

    rate = get_exchange_rate('UGX', target_currency)
    
    profits = {
        'revenue': round(total_revenue_ugx * rate, 2),
        'cost': round(total_cost_ugx * rate, 2),
        'expenses': round(total_expenses_ugx * rate, 2),
        'profit': round(net_profit_ugx * rate, 2),
        'margin': profit_margin,
        'daily_revenue': round(daily_revenue_ugx * rate, 2),
        'wallet_balance': round(wallet.balance * rate, 2),
        'currency': target_currency
    }

    sales_list = [{
        'name': s.name, 'code': s.code, 'qty': s.qty, 'min_stock': s.min_stock, 
        'cost': round(s.cost * rate, 2), 'sell': round(s.sell * rate, 2), 
        'tax_rate': s.tax_rate, 'sell_with_tax': round(s.sell_with_tax * rate, 2), 
        'total_sell': round(s.total_sell * rate, 2)
    } for s in sales]

    expenses_list = [{
        'desc': e.desc, 'amount': round(e.amount * rate, 2), 'date': e.date
    } for e in expenses]

    contacts_list = [{'name': c.name, 'phone': c.phone, 'type': c.c_type} for c in contacts]

    return render_template('index.html', user_email=user_email, sales=sales_list, expenses=expenses_list, contacts=contacts_list, profits=profits, t=t, current_lang=lang)

@app.route('/delete-sale/<int:index>', methods=['POST'])
def delete_sale(index):
    if 'user_email' not in session:
        return redirect(url_for('login'))
    sales = Sale.query.filter_by(user_email=session['user_email']).all()
    if 0 <= index < len(sales):
        db.session.delete(sales[index])
        db.session.commit()
    return redirect(url_for('index', currency=request.args.get('currency', 'UGX'), lang=request.args.get('lang', 'en')))

@app.route('/delete-expense/<int:index>', methods=['POST'])
def delete_expense(index):
    if 'user_email' not in session:
        return redirect(url_for('login'))
    expenses = Expense.query.filter_by(user_email=session['user_email']).all()
    if 0 <= index < len(expenses):
        db.session.delete(expenses[index])
        db.session.commit()
    return redirect(url_for('index', currency=request.args.get('currency', 'UGX'), lang=request.args.get('lang', 'en')))

@app.route('/delete-contact/<int:index>', methods=['POST'])
def delete_contact(index):
    if 'user_email' not in session:
        return redirect(url_for('login'))
    contacts = Contact.query.filter_by(user_email=session['user_email']).all()
    if 0 <= index < len(contacts):
        db.session.delete(contacts[index])
        db.session.commit()
    return redirect(url_for('index', currency=request.args.get('currency', 'UGX'), lang=request.args.get('lang', 'en')))

@app.route('/restock-item/<int:index>', methods=['POST'])
def restock_item(index):
    if 'user_email' not in session:
        return redirect(url_for('login'))
    currency = request.args.get('currency', 'UGX')
    lang = request.args.get('lang', 'en')
    sales = Sale.query.filter_by(user_email=session['user_email']).all()
    if 0 <= index < len(sales):
        add_qty = int(request.form.get('add_qty', 10))
        item = sales[index]
        item.qty += add_qty
        sell_with_tax = item.sell * (1 + (item.tax_rate / 100.0))
        item.total_sell = round(sell_with_tax * item.qty, 2)
        db.session.commit()
    return redirect(url_for('index', currency=currency, lang=lang))

@app.route('/receipt/<int:index>')
def receipt(index):
    if 'user_email' not in session:
        return redirect(url_for('login'))
    sales = Sale.query.filter_by(user_email=session['user_email']).all()
    currency = request.args.get('currency', 'UGX')
    rate = get_exchange_rate('UGX', currency)
    if 0 <= index < len(sales):
        sale = sales[index]
        sale_dict = {
            'name': sale.name, 'code': sale.code, 'qty': sale.qty, 
            'cost': round(sale.cost * rate, 2), 'sell': round(sale.sell * rate, 2), 
            'tax_rate': sale.tax_rate, 'sell_with_tax': round(sale.sell_with_tax * rate, 2), 
            'total_sell': round(sale.total_sell * rate, 2)
        }
        return render_template('receipt.html', sale=sale_dict, currency=currency, user_email=session['user_email'])
    return redirect(url_for('index'))

@app.route('/export-sales')
def export_sales():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    currency = request.args.get('currency', 'UGX')
    rate = get_exchange_rate('UGX', currency)
    sales = Sale.query.filter_by(user_email=session['user_email']).all()
    
    import io
    import csv
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Product Name', 'Barcode', 'Quantity', f'Cost Price ({currency})', f'Selling Price ({currency})', 'Tax Rate (%)', f'Total Sell ({currency})'])
    for s in sales:
        cw.writerow([s.name, s.code, s.qty, round(s.cost * rate, 2), round(s.sell * rate, 2), s.tax_rate, round(s.total_sell * rate, 2)])
    
    output = io.BytesIO()
    output.write(si.getvalue().encode('utf-8'))
    output.seek(0)
    return send_file(output, mimetype='text/csv', as_attachment=True, download_name=f'sales_report_{currency}.csv')

@app.route('/backup-data')
def backup_data():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    user_email = session['user_email']
    sales = Sale.query.filter_by(user_email=user_email).all()
    expenses = Expense.query.filter_by(user_email=user_email).all()
    contacts = Contact.query.filter_by(user_email=user_email).all()
    wallet = Wallet.query.filter_by(user_email=user_email).first()
    
    user_data = {
        'sales': [{'name': s.name, 'code': s.code, 'qty': s.qty, 'min_stock': s.min_stock, 'cost': s.cost, 'sell': s.sell, 'tax_rate': s.tax_rate, 'sell_with_tax': s.sell_with_tax, 'total_sell': s.total_sell, 'date': s.date} for s in sales],
        'expenses': [{'desc': e.desc, 'amount': e.amount, 'date': e.date} for e in expenses],
        'contacts': [{'name': c.name, 'phone': c.phone, 'type': c.c_type} for c in contacts],
        'wallet_balance': wallet.balance if wallet else 0.0,
        'subscription_active': wallet.subscription_active if wallet else False
    }
    
    import io
    import json
    output = io.BytesIO()
    output.write(json.dumps(user_data, indent=4).encode('utf-8'))
    output.seek(0)
    return send_file(output, mimetype='application/json', as_attachment=True, download_name='hub_backup.json')

@app.route('/restore-data', methods=['POST'])
def restore_data():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    currency = request.args.get('currency', 'UGX')
    lang = request.args.get('lang', 'en')
    file = request.files.get('backup_file')
    if file:
        try:
            content = file.read().decode('utf-8')
            restored_data = json.loads(content)
            user_email = session['user_email']
            
            Sale.query.filter_by(user_email=user_email).delete()
            Expense.query.filter_by(user_email=user_email).delete()
            Contact.query.filter_by(user_email=user_email).delete()
            
            for s in restored_data.get('sales', []):
                db.session.add(Sale(
                    user_email=user_email, name=s.get('name'), code=s.get('code', ''),
                    qty=s.get('qty', 1), min_stock=s.get('min_stock', 5), cost=s.get('cost', 0.0),
                    sell=s.get('sell', 0.0), tax_rate=s.get('tax_rate', 0.0),
                    sell_with_tax=s.get('sell_with_tax', 0.0), total_sell=s.get('total_sell', 0.0),
                    date=s.get('date', datetime.now().strftime('%Y-%m-%d'))
                ))
            
            for e in restored_data.get('expenses', []):
                db.session.add(Expense(
                    user_email=user_email, desc=e.get('desc'), amount=e.get('amount', 0.0),
                    date=e.get('date', datetime.now().strftime('%Y-%m-%d'))
                ))
            
            for c in restored_data.get('contacts', []):
                db.session.add(Contact(
                    user_email=user_email, name=c.get('name'), phone=c.get('phone', ''),
                    c_type=c.get('type', 'Customer')
                ))
            
            wallet = Wallet.query.filter_by(user_email=user_email).first()
            if not wallet:
                wallet = Wallet(user_email=user_email)
                db.session.add(wallet)
            wallet.balance = restored_data.get('wallet_balance', 0.0)
            wallet.subscription_active = restored_data.get('subscription_active', False)
            
            db.session.commit()
        except Exception:
            pass
    return redirect(url_for('index', currency=currency, lang=lang))

@app.route('/chat', methods=['POST'])
def chat():
    if 'user_email' not in session:
        return jsonify({'reply': 'Please log in to use the Hub assistant.'})
    
    req_data = request.get_json()
    user_message = req_data.get('message', '').strip()
    
    if not user_message:
        return jsonify({'reply': 'Please type a message.'})
    
    clean_msg = user_message.replace('"', '').lower()
    trigger_words = ['price', 'exchange', 'rate', 'cost of', 'how much', 'news', 'current', 'latest', 'weather', 'who is', 'what is a']
    needs_search = any(word in clean_msg for word in trigger_words)
    
    if needs_search:
        search_insights = search_web(user_message)
        if "No direct live web results found" in search_insights or "Could not fetch" in search_insights:
            reply = f"I searched the web for \"{user_message}\", but couldn't find active live results right now. Feel free to ask me another question!"
        else:
            reply = f"Here is what I found online regarding \"{user_message}\":\n\n{search_insights}"
    else:
        if 'profit' in clean_msg or 'margin' in clean_msg:
            reply = "To improve your profit margins, try reviewing your cost prices against market value, cutting down unnecessary operational expenses, or restocking fast-moving items before they run out!"
        elif 'stock' in clean_msg or 'inventory' in clean_msg:
            reply = "Keep an eye on your low stock alerts in the table above. You can quickly use the 'Restock' button to update quantities for items running low."
        elif 'expense' in clean_msg:
            reply = "Tracking your daily operational expenses accurately helps ensure your Net Profit calculation is precise."
        else:
            reply = "I'm your Hub Assistant! I can help you manage sales records, track expenses, check inventory levels, or search the live web for prices and general info."

    return jsonify({'reply': reply})

@app.route('/verify-payment', methods=['POST'])
def verify_payment():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    tid = request.form.get('tid')
    if tid:
        wallet = Wallet.query.filter_by(user_email=session['user_email']).first()
        if wallet:
            wallet.subscription_active = True
            db.session.commit()
    return redirect(url_for('index', currency=request.args.get('currency', 'UGX'), lang=request.args.get('lang', 'en')))

@app.route('/register')
def register():
    return '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Register Hub - Cloud Technologies</title>
        <link rel="manifest" href="/static/manifest.json">
        <meta name="theme-color" content="#007bff">
        <style>
            body { font-family: Arial, sans-serif; background-color: #f8f9fa; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
            .box { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 100%; max-width: 400px; text-align: center; }
            a { display: block; margin-top: 15px; background: #28a745; color: white; padding: 10px; text-decoration: none; border-radius: 4px; font-weight: bold; }
        </style>
    </head>
    <body>
        <div class="box">
            <h2>Create Your Cloud Business Hub</h2>
            <p style="font-size: 14px; color: #666;">Get your multi-tenant business sales and inventory management hub instantly!</p>
            <a href="/login">Get Started Now</a>
        </div>
    </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
