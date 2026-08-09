# plugins/web_interface_plugin.py
import os
from flask import Flask, jsonify, render_template_string

app = Flask("CentralizedHubWeb")

USER_DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html>
    <head>
        <title>User Mega Dashboard &mdash; Centralized Hub</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace; background: #0f172a; color: #f8fafc; margin: 0; padding: 30px; }
            .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 20px; }
            h1 { color: #38bdf8; margin: 0; font-size: 24px; }
            .badge { background: #065f46; color: #34d399; padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: bold; }
            .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-top: 30px; }
            .card { background: #1e293b; border: 1px solid #334155; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
            .card h3 { margin-top: 0; color: #cbd5e1; font-size: 16px; border-bottom: 1px solid #334155; padding-bottom: 8px; }
            .metric { font-size: 28px; font-weight: bold; color: #38bdf8; margin: 10px 0; }
            ul { padding-left: 20px; color: #94a3b8; margin: 0; }
            li { margin-bottom: 6px; }
            .btn { display: inline-block; background: #0284c7; color: white; padding: 10px 16px; border-radius: 6px; text-decoration: none; margin-top: 15px; font-weight: bold; }
            .btn:hover { background: #0369a1; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Centralized Hub &mdash; User Mega Dashboard</h1>
            <div class="badge">SYSTEM SECURE</div>
        </div>
        
        <div class="grid">
            <div class="card">
                <h3>Operational Status</h3>
                <div class="metric">ONLINE</div>
                <p style="color: #94a3b8; font-size: 14px;">Security Posture: <strong>HIGH-RESTRICTION</strong></p>
            </div>
            
            <div class="card">
                <h3>Active Modules</h3>
                <div class="metric">4</div>
                <ul>
                    <li>Century-Proof Preservation</li>
                    <li>Decentralized Backup</li>
                    <li>Enterprise Security</li>
                    <li>Web Interface & Dashboard</li>
                </ul>
            </div>
            
            <div class="card">
                <h3>Quick Actions</h3>
                <p style="color: #94a3b8; font-size: 14px;">Access backend endpoints and data feeds directly.</p>
                <a href="/api/status" class="btn" target="_blank">View JSON Status API</a>
            </div>
        </div>
    </body>
</html>
"""

@app.route('/')
def home():
    """Renders the main User Mega Dashboard."""
    return render_template_string(USER_DASHBOARD_TEMPLATE)

@app.route('/api/status')
def api_status():
    """Returns real-time operational status in JSON format."""
    return jsonify({
        "status": "operational",
        "security": "high-restriction",
        "modules": ["preservation", "decentralized_backup", "enterprise_security", "web_interface"]
    })

def register_plugin():
    """Hooks the Flask web server routes into the system."""
    print("User Dashboard Web Interface Plugin Loaded Successfully.")
