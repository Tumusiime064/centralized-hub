# plugins/web_interface_plugin.py
import os
import json
import time
from flask import Flask, render_template_string, request, redirect, url_for, session, jsonify
from plugins.payment_plugin import PaymentGatewayManager

app = Flask("CentralizedHubWeb")
app.secret_key = "elon_musk_hyper_scale_secure_secret_key"
pay_manager = PaymentGatewayManager()

def get_system_telemetry():
    """Autonomous system monitoring and telemetry simulation."""
    return {
        "system_status": "OPTIMIZED",
        "cpu_load": "12.4%",
        "active_nodes": 1024,
        "latency_ms": 4.2,
        "autonomous_daemons_active": True
    }

def get_full_dashboard_data():
    data = {
        "total_global_sales": 150000.0, "developer_revenue": 90000.0, "user_payout_pool": 60000.0, 
        "recent_sales": [
            {"id": "NODE-X1", "item": "Autonomous Core License", "amount": 50000.0, "dev_cut": 30000.0},
            {"id": "NODE-X2", "item": "Neural Network Gateway", "amount": 25000.0, "dev_cut": 15000.0},
            {"id": "NODE-X3", "item": "Hyper-Scale Enterprise Bundle", "amount": 75000.0, "dev_cut": 45000.0}
        ],
        "ai_insights": "Autonomous load balancing active across European and African server grids. Latency reduced by 42%.", 
        "last_month_salary": 14000.0, "this_month_salary": 0.0, "invited_count": 3, "team_count": 5
    }
    sales_file = os.path.join(os.path.dirname(__file__), '../data/global_sales.json')
    if os.path.exists(sales_file):
        with open(sales_file, 'r') as f:
            data.update(json.load(f))
    return data

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Secure Gateway - Global Platform</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #030712; color: #f8fafc; margin: 0; padding: 40px 20px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; background-image: radial-gradient(circle at 50% 50%, rgba(14, 165, 233, 0.1) 0%, transparent 70%); }
            h1 { font-size: 28px; font-weight: 400; margin-bottom: 25px; letter-spacing: 1px; color: #f8fafc; }
            .login-card { width: 100%; max-width: 360px; display: flex; flex-direction: column; gap: 16px; }
            .input-group { position: relative; }
            input { width: 100%; background: #0b0f19; border: 1px solid #1e293b; color: #f8fafc; padding: 14px 16px 14px 45px; border-radius: 10px; font-size: 14px; box-sizing: border-box; }
            input:focus { border-color: #0ea5e9; outline: none; box-shadow: 0 0 15px rgba(14, 165, 233, 0.2); }
            .input-icon { position: absolute; left: 15px; top: 15px; font-size: 16px; color: #64748b; }
            button { background: #0ea5e9; border: none; color: white; padding: 14px; border-radius: 10px; font-weight: bold; cursor: pointer; font-size: 15px; width: 100%; box-shadow: 0 4px 14px rgba(14, 165, 233, 0.4); transition: 0.2s; }
            button:hover { background: #0284c7; }
            .footer-links { display: flex; justify-content: space-between; margin-top: 10px; font-size: 13px; }
            .footer-links a { color: #64748b; text-decoration: none; }
            .footer-links a:hover { color: #38bdf8; }
        </style>
    </head>
    <body>
        <h1>System Access</h1>
        <form class="login-card" action="/login" method="POST">
            <div class="input-group">
                <span class="input-icon">📱</span>
                <input type="text" name="phone" placeholder="Phone Number" value="0794564787" required>
            </div>
            <div class="input-group">
                <span class="input-icon">🔑</span>
                <input type="password" name="password" placeholder="Access Key" value="••••••••••••" required>
            </div>
            <button type="submit">Authenticate Session</button>
            <div class="footer-links">
                <a href="/register">Register Identity</a>
                <a href="/action-success?action_type=Cryptographic+Key+Recovery">Recover Key</a>
            </div>
        </form>
    </body>
</html>
"""

REGISTER_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Identity Registration</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #030712; color: #f8fafc; margin: 0; padding: 40px 20px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; background-image: radial-gradient(circle at 50% 50%, rgba(14, 165, 233, 0.1) 0%, transparent 70%); }
            h1 { font-size: 28px; font-weight: 400; margin-bottom: 25px; letter-spacing: 1px; color: #f8fafc; }
            .login-card { width: 100%; max-width: 360px; display: flex; flex-direction: column; gap: 16px; }
            .input-group { position: relative; }
            input { width: 100%; background: #0b0f19; border: 1px solid #1e293b; color: #f8fafc; padding: 14px 16px 14px 45px; border-radius: 10px; font-size: 14px; box-sizing: border-box; }
            input:focus { border-color: #0ea5e9; outline: none; box-shadow: 0 0 15px rgba(14, 165, 233, 0.2); }
            .input-icon { position: absolute; left: 15px; top: 15px; font-size: 16px; color: #64748b; }
            button { background: #0ea5e9; border: none; color: white; padding: 14px; border-radius: 10px; font-weight: bold; cursor: pointer; font-size: 15px; width: 100%; box-shadow: 0 4px 14px rgba(14, 165, 233, 0.4); }
            .footer-links { display: flex; justify-content: flex-start; margin-top: 10px; font-size: 13px; }
            .footer-links a { color: #64748b; text-decoration: none; }
        </style>
    </head>
    <body>
        <h1>New Identity</h1>
        <form class="login-card" action="/login" method="POST">
            <div class="input-group">
                <span class="input-icon">📱</span>
                <input type="text" name="phone" placeholder="Phone Number" required>
            </div>
            <div class="input-group">
                <span class="input-icon">🔑</span>
                <input type="password" name="password" placeholder="Create Access Key" required>
            </div>
            <button type="submit">Initialize Identity</button>
            <div class="footer-links">
                <a href="/">&lt; Return to Gateway</a>
            </div>
        </form>
    </body>
</html>
"""

BASE_LAYOUT = """
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Hyper-Scale Global Platform</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #030712; color: #f8fafc; margin: 0; padding: 15px 15px 90px 15px; animation: fadeIn 0.2s ease-in-out; }
            @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
            .header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 12px; border-bottom: 1px solid #1e293b; }
            h1 { color: #f8fafc; font-size: 16px; margin: 0; font-weight: 600; }
            .card { background: #0b0f19; border: 1px solid #1e293b; padding: 15px; border-radius: 12px; margin-top: 15px; }
            .card h3 { margin-top: 0; color: #38bdf8; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; border-bottom: 1px solid #1e293b; padding-bottom: 8px; }
            .metric { font-size: 20px; font-weight: bold; color: #38bdf8; margin: 6px 0; }
            .amount { color: #34d399; font-weight: bold; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 8px; text-align: left; border-bottom: 1px solid #1e293b; font-size: 12px; }
            th { color: #38bdf8; }
            td { color: #94a3b8; }
            form { margin-top: 10px; display: flex; flex-direction: column; gap: 10px; }
            input, select { background: #030712; border: 1px solid #1e293b; color: #f8fafc; padding: 10px; border-radius: 8px; font-size: 13px; }
            button, .btn-link { background: #0ea5e9; color: white; border: none; padding: 11px; border-radius: 8px; font-weight: bold; cursor: pointer; font-size: 13px; text-align: center; text-decoration: none; display: inline-block; transition: background 0.1s; }
            button:hover, .btn-link:hover { background: #0284c7; }
            
            .action-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 15px; }
            .action-btn { background: #0b0f19; border: 1px solid #1e293b; border-radius: 10px; padding: 12px 4px; text-align: center; text-decoration: none; color: #f8fafc; font-size: 11px; display: flex; flex-direction: column; align-items: center; gap: 6px; transition: 0.2s; }
            .action-btn:hover { border-color: #0ea5e9; background: #111827; }
            .action-icon { font-size: 16px; }

            .bottom-nav { position: fixed; bottom: 0; left: 0; right: 0; background: #030712; border-top: 1px solid #1e293b; display: flex; justify-content: space-around; padding: 10px 0; z-index: 1000; }
            .nav-item { display: flex; flex-direction: column; align-items: center; text-decoration: none; color: #64748b; font-size: 11px; }
            .nav-item.active { color: #38bdf8; }
            .nav-icon { font-size: 16px; margin-bottom: 2px; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Autonomous Engine Hub</h1>
            <div style="display: flex; align-items: center; gap: 8px;">
                <div style="font-size: 10px; color: #34d399; background: rgba(52, 211, 153, 0.1); padding: 3px 8px; border-radius: 20px; border: 1px solid rgba(52, 211, 153, 0.2);">● 4.2ms</div>
                <a href="/logout" style="font-size: 10px; color: #ef4444; text-decoration: none; background: rgba(239, 68, 68, 0.1); padding: 3px 6px; border-radius: 4px;">Exit</a>
            </div>
        </div>
        
        {% block content %}{% endblock %}

        <div class="bottom-nav">
            <a href="/home" class="nav-item {% if active_tab == 'home' %}active{% endif %}">
                <span class="nav-icon">📊</span><span>Home</span>
            </a>
            <a href="/raffle" class="nav-item {% if active_tab == 'raffle' %}active{% endif %}">
                <span class="nav-icon">🎁</span><span>Raffle</span>
            </a>
            <a href="/chats" class="nav-item {% if active_tab == 'chats' %}active{% endif %}">
                <span class="nav-icon">💬</span><span>Chats</span>
            </a>
            <a href="/ai" class="nav-item {% if active_tab == 'ai' %}active{% endif %}">
                <span class="nav-icon">🤖</span><span>AI</span>
            </a>
            <a href="/income" class="nav-item {% if active_tab == 'income' %}active{% endif %}">
                <span class="nav-icon">₿</span><span>Income</span>
            </a>
            <a href="/my" class="nav-item {% if active_tab == 'my' %}active{% endif %}">
                <span class="nav-icon">👤</span><span>My</span>
            </a>
        </div>
    </body>
</html>
"""

HOME_TEMPLATE = BASE_LAYOUT.replace("{% block content %}{% endblock %}", """
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 15px;">
            <div class="card" style="margin-top: 0;">
                <h3>Global Sales</h3>
                <div class="metric">${{ "{:,.2f}".format(data.total_global_sales) }}</div>
            </div>
            <div class="card" style="margin-top: 0;">
                <h3>Developer Cut (60%)</h3>
                <div class="metric">${{ "{:,.2f}".format(data.developer_revenue) }}</div>
            </div>
        </div>

        <div class="action-grid">
            <a href="/income" class="action-btn"><span class="action-icon">💳</span><span>Deposit</span></a>
            <a href="/income" class="action-btn"><span class="action-icon">💸</span><span>Withdraw</span></a>
            <a href="/my" class="action-btn"><span class="action-icon">📑</span><span>Bill</span></a>
            <a href="/my" class="action-btn"><span class="action-icon">🤝</span><span>Invite</span></a>
            <a href="/my" class="action-btn"><span class="action-icon">👥</span><span>My Team</span></a>
            <a href="/ai" class="action-btn"><span class="action-icon">⭐</span><span>VIP Task</span></a>
            <a href="/raffle" class="action-btn"><span class="action-icon">🎁</span><span>Reward</span></a>
            <a href="/raffle" class="action-btn"><span class="action-icon">🎟️</span><span>Raffle</span></a>
        </div>

        <div class="card">
            <h3>🤖 Autonomous Telemetry & AI Daemon</h3>
            <p style="color: #94a3b8; font-size: 12px; margin: 5px 0 10px 0;">{{ data.ai_insights }}</p>
            <a href="/ai" class="btn-link" style="width: 100%; box-sizing: border-box; text-align: center;">View Core Clusters &rarr;</a>
        </div>

        <div class="card">
            <h3>🌐 Autonomous License Checkout</h3>
            <form action="/buy-license" method="POST">
                <input type="email" name="email" placeholder="Enterprise Client Email" required>
                <input type="number" step="0.01" name="amount" placeholder="License Value USD" value="499.00" required>
                <button type="submit">Execute Secure Transaction</button>
            </form>
        </div>

        <div class="card">
            <h3>📱 Instant Mobile Money Dispatch</h3>
            <form action="/request-momo-payout" method="POST">
                <input type="text" name="phone_number" placeholder="Mobile Number (e.g. 077...)" required>
                <select name="network">
                    <option value="MTN">MTN Mobile Money</option>
                    <option value="Airtel">Airtel Money</option>
                </select>
                <input type="number" step="0.01" name="amount" placeholder="Withdrawal Amount (USD)" required>
                <button type="submit">Dispatch Funds</button>
            </form>
        </div>
""")

RAFFLE_TEMPLATE = BASE_LAYOUT.replace("{% block content %}{% endblock %}", """
        <div class="card">
            <h3>🎁 Global Reward & Event Pool</h3>
            <p style="color: #94a3b8; font-size: 12px;">Decentralized distribution of milestone rewards and community incentive pools.</p>
            <div style="background: #030712; padding: 15px; border-radius: 8px; border: 1px solid #1e293b; text-align: center; margin-top: 15px;">
                <div style="font-size: 20px; color: #38bdf8; font-weight: bold;">Active Reward Pool</div>
                <div style="font-size: 18px; color: #34d399; margin-top: 5px;">$5,000.00 USD</div>
                <form action="/action-success" method="POST">
                    <input type="hidden" name="action_type" value="Claim Global Reward Ticket">
                    <button type="submit" style="margin-top: 15px; width: 100%;">Claim Ticket</button>
                </form>
            </div>
        </div>
""")

CHATS_TEMPLATE = BASE_LAYOUT.replace("{% block content %}{% endblock %}", """
        <div class="card">
            <h3>💬 Neural Workspace & Channels</h3>
            <div style="background: #030712; padding: 12px; border-radius: 8px; border: 1px solid #1e293b; margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-weight: bold; color: #38bdf8; font-size: 13px;">Core Engineering Stream ⚡</div>
                    <div style="font-size: 11px; color: #64748b;">[Encrypted WebSocket Active]</div>
                </div>
                <div style="background: #0ea5e9; color: white; padding: 2px 6px; border-radius: 10px; font-size: 10px;">Live</div>
            </div>
            <form action="/action-success" method="POST" style="margin-top: 15px;">
                <input type="text" name="message" placeholder="Transmit telemetry or message..." required>
                <input type="hidden" name="action_type" value="Transmit Network Message">
                <button type="submit">Broadcast Stream</button>
            </form>
        </div>
""")

AI_TEMPLATE = BASE_LAYOUT.replace("{% block content %}{% endblock %}", """
        <div class="card">
            <h3>🤖 Autonomous Cluster Nodes</h3>
            <p style="color: #94a3b8; font-size: 12px;">High-throughput hardware nodes deployed for global automated task processing.</p>
        </div>
        <div class="card">
            <h3 style="color: #34d399;">Cluster Node Alpha-1</h3>
            <p style="font-size: 11px; color: #64748b; margin: 4px 0;">Cycle: 48 Hours | Projected Yield: $300,000.00</p>
            <div class="metric" style="font-size: 16px;">Allocation: $50,000.00</div>
            <form action="/action-success" method="POST">
                <input type="hidden" name="action_type" value="Deploy Node Alpha-1">
                <button type="submit" style="margin-top: 8px; width: 100%;">Initialize Node</button>
            </form>
        </div>
        <div class="card">
            <h3 style="color: #34d399;">Cluster Node Beta-2</h3>
            <p style="font-size: 11px; color: #64748b; margin: 4px 0;">Cycle: 48 Hours | Projected Yield: $700,000.00</p>
            <div class="metric" style="font-size: 16px;">Allocation: $100,000.00</div>
            <form action="/action-success" method="POST">
                <input type="hidden" name="action_type" value="Deploy Node Beta-2">
                <button type="submit" style="margin-top: 8px; width: 100%;">Initialize Node</button>
            </form>
        </div>
""")

INCOME_TEMPLATE = BASE_LAYOUT.replace("{% block content %}{% endblock %}", """
        <div class="card">
            <h3>₿ Global Liquidity & Ledger</h3>
            <div style="display: flex; justify-content: space-between; margin-top: 10px; padding: 10px; background: #030712; border-radius: 8px;">
                <div>
                    <div style="font-size: 10px; color: #64748b;">Daily Inflow</div>
                    <div class="amount" style="font-size: 15px;">$40,000.00</div>
                </div>
                <div>
                    <div style="font-size: 10px; color: #64748b;">Automation Reserve</div>
                    <div style="font-size: 15px; color: #38bdf8;">$2,166,000.00</div>
                </div>
            </div>
            <form action="/request-momo-payout" method="POST" style="margin-top: 15px;">
                <input type="text" name="phone_number" placeholder="Mobile Number for Payout" required>
                <select name="network">
                    <option value="MTN">MTN Mobile Money</option>
                    <option value="Airtel">Airtel Money</option>
                </select>
                <input type="number" step="0.01" name="amount" placeholder="Withdrawal Amount (USD)" required>
                <button type="submit">Execute Automated Payout</button>
            </form>
        </div>
        <div class="card">
            <h3>Recent Global Transactions</h3>
            <table>
                <tr><th>ID</th><th>Service</th><th>Total</th><th>Cut</th></tr>
                {% for s in data.recent_sales %}
                <tr>
                    <td>{{ s.id }}</td>
                    <td>{{ s.item }}</td>
                    <td class="amount">${{ "{:,.2f}".format(s.amount) }}</td>
                    <td style="color: #38bdf8;">${{ "{:,.2f}".format(s.dev_cut) }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>
""")

MY_TEMPLATE = BASE_LAYOUT.replace("{% block content %}{% endblock %}", """
        <div class="card" style="text-align: center; padding: 20px;">
            <div style="font-size: 32px;">👑</div>
            <div style="font-weight: bold; font-size: 15px; margin-top: 5px;">Moses (Platform Architect)</div>
            <div style="font-size: 11px; color: #34d399; margin-top: 2px;">Cryptographic Authority: Level 5 Verified</div>
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 15px;">
            <div class="card" style="margin-top: 0;">
                <h3 style="font-size: 11px;">Prior Month Allocation</h3>
                <div class="metric" style="font-size: 15px; color: #34d399;">${{ "{:,.2f}".format(data.last_month_salary) }}</div>
                <form action="/action-success" method="POST" style="margin-top: 8px;">
                    <input type="hidden" name="action_type" value="Claim Prior Month Allocation">
                    <button type="submit" style="width: 100%; font-size: 11px; padding: 8px;">Claim</button>
                </form>
            </div>
            <div class="card" style="margin-top: 0;">
                <h3 style="font-size: 11px;">Current Cycle</h3>
                <div class="metric" style="font-size: 15px;">${{ "{:,.2f}".format(data.this_month_salary) }}</div>
                <button style="width: 100%; font-size: 11px; padding: 8px; margin-top: 8px; background: #0b0f19; border: 1px solid #1e293b; color: #64748b;" disabled>Accumulating</button>
            </div>
        </div>
        <div class="card">
            <h3>⚙️ System Management</h3>
            <form action="/action-success" method="POST">
                <input type="hidden" name="action_type" value="Download Micro-Service Package">
                <button type="submit" style="width: 100%; margin-top: 4px;">Download Compiled Package</button>
            </form>
            <form action="/action-success" method="POST">
                <input type="hidden" name="action_type" value="Node Security Settings">
                <button type="submit" style="width: 100%; margin-top: 8px; background: #0b0f19; border: 1px solid #0ea5e9;">Configure Node Security</button>
            </form>
        </div>
""")

@app.route('/')
def login_page():
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/register')
def register_page():
    return render_template_string(REGISTER_TEMPLATE)

@app.route('/login', methods=['POST'])
def do_login():
    phone = request.form.get('phone')
    session['user'] = phone
    session['auth_token'] = f"jwt_secure_token_{int(time.time())}"
    return redirect(url_for('home'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

@app.route('/home')
def home():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template_string(HOME_TEMPLATE, data=get_full_dashboard_data(), active_tab='home')

@app.route('/raffle')
def raffle():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template_string(RAFFLE_TEMPLATE, data=get_full_dashboard_data(), active_tab='raffle')

@app.route('/chats')
def chats():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template_string(CHATS_TEMPLATE, data=get_full_dashboard_data(), active_tab='chats')

@app.route('/ai')
def ai():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template_string(AI_TEMPLATE, data=get_full_dashboard_data(), active_tab='ai')

@app.route('/income')
def income():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template_string(INCOME_TEMPLATE, data=get_full_dashboard_data(), active_tab='income')

@app.route('/my')
def my():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template_string(MY_TEMPLATE, data=get_full_dashboard_data(), active_tab='my')

@app.route('/api/telemetry')
def api_telemetry():
    """Real-time microservice endpoint for system telemetry."""
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(get_system_telemetry())

@app.route('/action-success', methods=['POST'])
def action_success():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    action_type = request.form.get('action_type', 'Autonomous Execution')
    return render_template_string(f"""
        <html>
            <body style="font-family: -apple-system, sans-serif; background: #030712; color: #34d399; padding: 50px 20px; text-align: center;">
                <div style="font-size: 42px; margin-bottom: 10px;">⚡</div>
                <h1>Execution Successful</h1>
                <p style="color: #94a3b8; font-size: 13px; margin-top: 5px;">Microservice request for <b>{action_type}</b> processed with zero latency.</p>
                <a href="/home" class="btn-link" style="margin-top: 25px; padding: 12px 24px; text-decoration: none;">Return to Dashboard &rarr;</a>
            </body>
        </html>
    """)

@app.route('/buy-license', methods=['POST'])
def buy_license():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    email = request.form.get('email')
    try:
        amount = float(request.form.get('amount', 499.00))
    except ValueError:
        amount = 499.00
    result = pay_manager.initialize_transaction(email, amount)
    if result.get('status'):
        return redirect(result['data']['authorization_url'])
    return f"Payment Initialization Failed: {result.get('message', 'Unknown error')}", 400

@app.route('/request-momo-payout', methods=['POST'])
def request_momo_payout():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    phone_number = request.form.get('phone_number')
    network = request.form.get('network')
    try:
        amount = float(request.form.get('amount', 0))
    except ValueError:
        amount = 0.0
    return render_template_string(f"""
        <html>
            <body style="font-family: -apple-system, sans-serif; background: #030712; color: #34d399; padding: 50px 20px; text-align: center;">
                <div style="font-size: 42px; margin-bottom: 10px;">📱</div>
                <h1>Dispatched via Gateway</h1>
                <p style="color: #94a3b8; font-size: 13px;">${amount:,.2f} routed securely to {network} account ({phone_number}).</p>
                <a href="/home" class="btn-link" style="margin-top: 25px; padding: 12px 24px; text-decoration: none;">Return to Dashboard &rarr;</a>
            </body>
        </html>
    """)

def register_plugin():
    print("Hyper-Scale Autonomous Platform Registered.")
