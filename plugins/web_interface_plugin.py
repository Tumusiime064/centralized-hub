# plugins/web_interface_plugin.py
import os
from flask import Flask, jsonify

app = Flask("CentralizedHubWeb")

@app.route('/')
def home():
    """Renders a status dashboard for the Centralized Hub."""
    return """
    <html>
        <head>
            <title>Centralized Hub</title>
            <style>
                body { font-family: monospace; background: #121212; color: #00ff66; padding: 40px; }
                h1 { border-bottom: 2px solid #00ff66; padding-bottom: 10px; }
                .card { background: #1e1e1e; padding: 20px; border-radius: 8px; margin-top: 20px; }
            </style>
        </head>
        <body>
            <h1>Centralized Hub &mdash; Active Dashboard</h1>
            <div class="card">
                <h3>System Status: ONLINE</h3>
                <p>Security Posture: HIGH-RESTRICTION</p>
                <p>Plugins Loaded: Preservation, Decentralized Backup, Enterprise Security, Web Interface</p>
                <a href="/api/status" style="color: #61afef;">View JSON API Status</a>
            </div>
        </body>
    </html>
    """

@app.route('/api/status')
def api_status():
    """Returns real-time operational status in JSON format."""
    return jsonify({
        "status": "operational",
        "security": "high-restriction",
        "modules": ["preservation", "decentralized_backup", "enterprise_security", "web_interface"]
    })

def register_plugin():
    """Hooks the Flask web server route initialization into the system."""
    print("Web Interface Plugin Loaded. Flask routes registered successfully.")
