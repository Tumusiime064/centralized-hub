# plugins/decentralized_backup_plugin.py
import os
import glob
import zipfile
from datetime import datetime

BACKUP_ROOT = os.path.join(os.path.dirname(__file__), '../archives')
DIST_DIR = os.path.join(os.path.dirname(__file__), '../decentralized_bundles')

def create_decentralized_bundle():
    """Bundles the latest archival snapshots into an encrypted/portable archive for peer distribution."""
    if not os.path.exists(DIST_DIR):
        os.makedirs(DIST_DIR, exist_ok=True)
        
    # Find the latest snapshot directory
    snapshot_pattern = os.path.join(BACKUP_ROOT, 'snapshot_*')
    snapshots = sorted(glob.glob(snapshot_pattern))
    
    if not snapshots:
        print("Decentralized Backup: No snapshots found to bundle.")
        return
        
    latest_snapshot = snapshots[-1]
    snapshot_name = os.path.basename(latest_snapshot)
    bundle_filename = os.path.join(DIST_DIR, f"{snapshot_name}_bundle.zip")
    
    # Create a portable zip bundle for decentralized distribution
    with zipfile.ZipFile(bundle_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(latest_snapshot):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, os.path.dirname(latest_snapshot))
                zipf.write(file_path, arcname)
                
    print(f"Decentralized Backup: Portable distribution bundle created at {bundle_filename}")

def register_plugin():
    """Hook into system startup to generate decentralized distribution bundles."""
    print("Decentralized Backup Plugin Loaded.")
    create_decentralized_bundle()
