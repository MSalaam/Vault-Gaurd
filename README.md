#  Vault-Gaurd: Active Deception & File Integrity Monitor (FIM)

Vault-Gaurd is a proactive host-based security tool designed to detect, log, and automatically mitigate unauthorized file tampering and sabotage. Built with Python and Streamlit, it utilizes cryptographic hashing and real-time file system observers to provide a "self-healing" honey-token environment.

##  Key Features
- **SHA-256 Integrity Engine**: Establishes a "Gold Standard" baseline for sensitive files. Any sub-bit modification triggers a hash-mismatch alert.
- **Self-Healing "Hydra" Logic**: Automatically restores deleted or moved files using a multi-threaded retry loop to overcome OS file-locking race conditions.
- **Adversary Emulation**: Built-in attack simulator to demonstrate real-time response to "Smash and Grab" or "Exfiltration" scenarios.
- **Deep Forensic Inspector**: Allows analysts to compare observed malicious hashes against baseline cryptographic signatures.

##  Tech Stack
- **Language**: Python 3.12+
- **Monitoring**: Watchdog (Polling Observer for WSL/NTFS compatibility)
- **UI/Dashboard**: Streamlit
- **Forensics**: Hashlib (SHA-256), Pandas

##  Forensic Testing Scenarios
To demonstrate the system's capabilities, the following "Attacks" can be simulated:

1. **Tampering (Integrity Violation)**:
   `echo "malicious_data" >> sensitive_data/db_config.json`
   *Result: Immediate hash mismatch detected.*

2. **Exfiltration (Unauthorized Move)**:
   `mv sensitive_data/financial_data.csv /tmp/stolen.csv`
   *Result: File theft detected; original asset instantly restored in vault.*

3. **Sabotage (Deletion)**:
   `rm sensitive_data/root_access.txt`
   *Result: Sabotage detected; file recreated via Self-Healing engine.*

##  Installation & Setup
1. Clone the repository to your WSL/Linux environment.
2. Create a virtual environment: `python3 -m venv vg_env`
3. Install dependencies: `./vg_env/bin/pip install streamlit pandas watchdog`
4. Run the dashboard: `./vg_env/bin/streamlit run vault_guard.py`
