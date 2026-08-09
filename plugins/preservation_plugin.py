# plugins/preservation_plugin.py
import os
import json
import hashlib
import shutil
from datetime import datetime

BACKUP_DIR = os.path.join(os.path.dirname(__file__), '../archives')

def generate_integrity_manifest():
    """Generates SHA-256 checksums for core data files to ensure long-term integrity."""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    data_files = ['database.json', 'sales.json', 'licenses.json', 'manifest.json']
    
    manifest = {}
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    snapshot_dir = os.path.join(BACKUP_DIR, f"snapshot_{timestamp}")
    os.makedirs(snapshot_dir, exist_ok=True)
    
    for filename in data_files:
        file_path = os.path.join(root_dir, filename)
        if os.path.exists(file_path):
            shutil.copy(file_path, snapshot_dir)
            with open(file_path, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
                manifest[filename] = file_hash

    manifest_path = os.path.join(snapshot_dir, 'integrity_manifest.json')
    with open(manifest_path, 'w') as mf:
        json.dump(manifest, mf, indent=4)
        
    print(f"Century-Proof Preservation: Snapshot successfully secured at {snapshot_dir}")

def register_plugin():
    """Hook into the core system startup to run preservation checks."""
    print("Century-Proof Data Preservation & Security Plugin Loaded.")
    generate_integrity_manifest()
