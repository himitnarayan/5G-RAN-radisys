import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from io import StringIO

# ==========================================
# 1. Sample Data and Log Parsing Logic
# ==========================================

# Simulated gNB Console/Trace Log
log_data = """
2026-02-27 10:01:00.123 [MAC] INFO: UE_ID=4091 Event=SCHEDULING CQI=14 MCS=28 BLER=0.01 TPUT=850
2026-02-27 10:01:00.145 [MAC] INFO: UE_ID=4092 Event=SCHEDULING CQI=7 MCS=12 BLER=0.15 TPUT=120
2026-02-27 10:01:00.160 [PHY] WARN: UE_ID=4092 Event=RETRANSMISSION HARQ_ID=3
2026-02-27 10:01:00.180 [MAC] INFO: UE_ID=4091 Event=SCHEDULING CQI=15 MCS=28 BLER=0.00 TPUT=880
2026-02-27 10:01:00.195 [RRC] INFO: UE_ID=4093 Event=RRC_SETUP_REQ Cause=mo-Data
2026-02-27 10:01:00.210 [MAC] INFO: UE_ID=4092 Event=SCHEDULING CQI=8 MCS=14 BLER=0.08 TPUT=250
2026-02-27 10:01:00.235 [MAC] INFO: UE_ID=4091 Event=SCHEDULING CQI=13 MCS=27 BLER=0.02 TPUT=800
2026-02-27 10:01:00.250 [MAC] INFO: UE_ID=4093 Event=SCHEDULING CQI=10 MCS=20 BLER=0.05 TPUT=500
"""

# Compile Regex Pattern with named groups
log_pattern = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3})\s+"
    r"\[(?P<layer>\w+)\]\s+"
    r"(?P<level>\w+):\s+"
    r"UE_ID=(?P<ue_id>\d+)\s+"
    r"(?:Event=(?P<event>[\w_-]+))?"
    r"(?:\s+CQI=(?P<cqi>\d+)\s+MCS=(?P<mcs>\d+)\s+BLER=(?P<bler>[\d\.]+)\s+TPUT=(?P<tput>\d+))?"
    r"(?:\s+HARQ_ID=(?P<harq_id>\d+))?"
    r"(?:\s+Cause=(?P<cause>[\w-]+))?"
)

def parse_logs_to_dataframe(log_text):
    """Parses text logs into a Pandas DataFrame."""
    parsed_records = []
    for line in log_text.strip().split('\n'):
        match = log_pattern.match(line)
        if match:
            parsed_records.append(match.groupdict())
            
    df = pd.DataFrame(parsed_records)
    
    # Data Cleaning & Type Conversion
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    numeric_cols = ['ue_id', 'cqi', 'mcs', 'bler', 'tput', 'harq_id']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
    return df

# ==========================================
# 2. Main Execution & Visualization
# ==========================================

# Parse the logs and create the main DataFrame
df_logs = parse_logs_to_dataframe(log_data)

# Filter for MAC layer data, as that's where CQI and TPUT live
df_mac = df_logs[df_logs['layer'] == 'MAC'].copy()

# Drop rows with NaN values in critical columns for plotting
df_mac.dropna(subset=['tput', 'cqi', 'ue_id'], inplace=True)

# Set a nice aesthetic theme for the plots
sns.set_theme(style="whitegrid")

# --- Plot 1: Throughput Time Series per UE ---
plt.figure(figsize=(12, 6))
sns.lineplot(
    data=df_mac,
    x="timestamp",
    y="tput",
    hue="ue_id", # Different color for each UE
    palette="tab10",
    marker="o"
)
plt.title('UE Throughput Over Time', fontsize=16)
plt.xlabel('Timestamp', fontsize=12)
plt.ylabel('Throughput (TPUT)', fontsize=12)
plt.xticks(rotation=45)
plt.legend(title='UE ID')
plt.tight_layout()


# --- Plot 2: CQI vs. Throughput Correlation ---
plt.figure(figsize=(10, 6))
# A scatter plot is perfect for showing the relationship between two variables.
sns.scatterplot(
    data=df_mac,
    x="cqi",
    y="tput",
    hue="ue_id", # Color points by UE to see individual behavior
    palette="tab10",
    s=100, # Marker size
    alpha=0.7 # Marker transparency
)
plt.title('Correlation: Channel Quality (CQI) vs. Throughput', fontsize=16)
plt.xlabel('Channel Quality Indicator (CQI)', fontsize=12)
plt.ylabel('Throughput (TPUT)', fontsize=12)
plt.legend(title='UE ID')
plt.grid(True, which='both', linestyle='--', linewidth=0.5)
plt.tight_layout()

# Display the plots
plt.show()