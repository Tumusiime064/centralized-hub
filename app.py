# app.py
import os
import importlib
import sys

# Setup plugin directory tracking
PLUGINS_DIR = os.path.join(os.path.dirname(__file__), 'plugins')
sys.path.append(PLUGINS_DIR)

loaded_plugins = {}

def load_plugins():
    """Dynamically scan and load all extensions from the plugins directory globally."""
    if not os.path.exists(PLUGINS_DIR):
        os.makedirs(PLUGINS_DIR)
        
    for filename in os.listdir(PLUGINS_DIR):
        if filename.endswith('.py') and not filename.startswith('_'):
            plugin_name = filename[:-3]
            try:
                module = importlib.import_module(plugin_name)
                if hasattr(module, 'register_plugin'):
                    module.register_plugin()
                    loaded_plugins[plugin_name] = module
                    print(f"Loaded global plugin successfully: {plugin_name}")
            except Exception as e:
                print(f"Error loading global plugin {plugin_name}: {e}")

# Core global application startup sequence
if __name__ == '__main__':
    print("Starting Centralized Hub - Global Edition...")
    load_plugins()
    
    # Fetch port configuration for global cloud hosting (defaults to 5000 locally)
    port = int(os.environ.get("PORT", 5000))
    
    # Import and start the web interface server globally
    try:
        from plugins.web_interface_plugin import app as web_app
        print(f"Launching Global Web Server on 0.0.0.0:{port}")
        web_app.run(host='0.0.0.0', port=port, debug=False)
    except Exception as e:
        print(f"Global web server startup failed: {e}")
