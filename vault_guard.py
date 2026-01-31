import streamlit as st
import pandas as pd
import time
import threading
import os
import hashlib
import subprocess
from watchdog.observers.polling import PollingObserver as Observer
from watchdog.events import FileSystemEventHandler
import vg_shared

# --- 1. CONFIG & RESET LOGIC ---
st.set_page_config(page_title="VAULT-GUARD | PRO", layout="wide")
VAULT_DIR = "sensitive_data"

def reset_vault():
    """Ensures the environment is exactly the same for every demo."""
    if not os.path.exists(VAULT_DIR):
        os.makedirs(VAULT_DIR)
    for name, content in vg_shared.honey_tokens.items():
        path = os.path.join(VAULT_DIR, name)
        with open(path, "w") as f:
            f.write(content)

if "initialized_vault" not in st.session_state:
    reset_vault()
    st.session_state.initialized_vault = True

# --- 2. ROBUST ENGINE ---
class VaultEventHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if not event.is_directory:
            self.verify_integrity(event.src_path, "INTEGRITY_TAMPER")

    def on_deleted(self, event):
        if not event.is_directory:
            filename = os.path.basename(event.src_path)
            if filename in vg_shared.honey_tokens:
                # If it's the financial data, call it Exfiltration, otherwise Sabotage
                action_name = "EXFILTRATION (MOVED)" if "financial" in filename else "SABOTAGE (DELETED)"
                self.trigger_alert(filename, action_name, "CRITICAL")
                self.heal_file(filename)

    def verify_integrity(self, filepath, action_type):
        filename = os.path.basename(filepath)
        if filename in vg_shared.baseline_hashes:
            try:
                with open(filepath, 'rb') as f:
                    current_hash = hashlib.sha256(f.read()).hexdigest()
                if current_hash != vg_shared.baseline_hashes[filename]:
                    self.trigger_alert(filename, action_type, "CRITICAL", current_hash)
            except: pass

    def trigger_alert(self, filename, action, severity, current_hash="N/A"):
        
        mitigation_status = "AUTO_HEALED" if "DELETED" in action or "MOVED" in action else "DETECTED"
        vg_shared.alert_queue.put({
            "Timestamp": time.strftime("%H:%M:%S"),
            "Target": filename,
            "Event": action,
            "Severity": severity,
            "Hash_Observed": current_hash,
            "Mitigation": mitigation_status
        })

    def heal_file(self, filename):
        """Self-Healing with aggressive retry for WSL/NTFS race conditions."""
        path = os.path.join(VAULT_DIR, filename)
        content = vg_shared.honey_tokens.get(filename)
        time.sleep(0.4) # Brief pause for WSL to release file handle
        for _ in range(10): # 10 retries
            try:
                with open(path, "w") as f:
                    f.write(content)
                if os.path.exists(path): break
            except: time.sleep(0.2)

def start_observer():
    observer = Observer()
    observer.schedule(VaultEventHandler(), path=VAULT_DIR, recursive=False)
    observer.start()
    while True: time.sleep(1)

if not vg_shared.initialized:
    threading.Thread(target=start_observer, daemon=True).start()
    vg_shared.initialized = True

# --- 3. UI & SIMULATOR ---
def run_attack_sim():
    # Use Popen with bash specifically for WSL compatibility
    cmd = "echo 'TAMPERED' > sensitive_data/db_config.json; rm sensitive_data/root_access.txt"
    subprocess.Popen(cmd, shell=True, executable='/bin/bash')
    st.toast("🚨 Adversary Emulation Active!")

st.title("🛡️ VAULT-GUARD: Enterprise Forensic Deck")

if "alerts" not in st.session_state: st.session_state.alerts = []
while not vg_shared.alert_queue.empty():
    st.session_state.alerts.append(vg_shared.alert_queue.get())

c1, c2, c3 = st.columns([2, 1, 1])
c1.metric("DEFENSE SYSTEM", "ACTIVE" if not st.session_state.alerts else "UNDER ATTACK")
if c2.button("⚡ LAUNCH ATTACK SIM"): run_attack_sim()
if c3.button("🔄 RESET ENVIRONMENT"): 
    reset_vault()
    st.session_state.alerts = []
    st.rerun()

st.divider()

# Layout
left, right = st.columns([1, 2])
with left:
    st.subheader("📁 Vault Assets")
    for name, h in vg_shared.baseline_hashes.items():
        with st.expander(f"📄 {name}"):
            st.code(h, language="bash")

with right:
    st.subheader("🚨 Incident Telemetry")
    if st.session_state.alerts:
        df = pd.DataFrame(st.session_state.alerts).sort_values("Timestamp", ascending=False)
        
        # We now keep 'Mitigation' so you can see "AUTO_HEALED" vs "DETECTED"
        st.dataframe(
            df[['Timestamp', 'Target', 'Event', 'Mitigation']], 
            use_container_width=True, 
            hide_index=True
        )
        
        # Forensic Detail Selector
        st.divider()
        st.subheader("🔍 Deep Forensic Inspector")
        selected_index = st.selectbox(
            "Select incident to inspect hash tampering:", 
            range(len(df)), 
            format_func=lambda x: f"{df.iloc[x]['Timestamp']} - {df.iloc[x]['Target']}"
        )
        
        detail = df.iloc[selected_index]
        st.warning(f"Forensic Hash Observed: `{detail['Hash_Observed']}`")
    else:
        st.success("Vault Secure. No telemetry to report.")

time.sleep(1)
st.rerun()