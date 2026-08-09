import os
import importlib
import sys

# Setup plugin directory tracking
PLUGINS_DIR = os.path.join(os.path.dirname(__file__), 'plugins')
sys.path.append(PLUGINS_DIR)

loaded_plugins = {}

def load_plugins():
    """Dynamically scan and load all extensions from the plugins directory."""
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
                    print(f"Loaded plugin successfully: {plugin_name}")
            except Exception as e:
                print(f"Error loading plugin {plugin_name}: {e}")

# Core application startup sequence
if __name__ == '__main__':
    print("Starting Centralized Hub...")
    load_plugins()
    
    # Import and start the web interface server
    try:
        from plugins.web_interface_plugin import app as web_app
        print("Launching Web Server on http://127.0.0.1:5000")
        web_app.run(host='0.0.0.0', port=5000, debug=False)
    except Exception as e:
        print(f"Web server startup failed: {e}")
