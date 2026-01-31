import queue
import hashlib

# Comm channels
alert_queue = queue.Queue()

# The Honey-Tokens and their "Gold Standard" content
honey_tokens = {
    "root_access.txt": "SECRET_ROOT_KEY_9921_AFX",
    "financial_data.csv": "ID,REVENUE,TAX_CODE\n1,500000,TX-99",
    "db_config.json": '{"db_user": "admin", "db_pass": "P@ssw0rd123"}'
}

# Dictionary to store the original SHA-256 hashes
baseline_hashes = {}

def calculate_hash(content):
    return hashlib.sha256(content.encode()).hexdigest()

# Populate baseline
for file, content in honey_tokens.items():
    baseline_hashes[file] = calculate_hash(content)

initialized = False