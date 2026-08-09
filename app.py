from flask import Flask
from plugins.web_interface_plugin import app as web_app, register_plugin

# Register all web interface routes and telemetry daemons
register_plugin()

if __name__ == "__main__":
    # Bind to 0.0.0.0 and port 10000 for cloud container hosting
    web_app.run(host="0.0.0.0", port=10000)
