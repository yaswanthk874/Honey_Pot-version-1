import streamlit as st
import json
import time
import pandas as pd
import os

# Configuration
LOG_FILE = "honeypot_events.json"

st.set_page_config(layout="wide", page_title="AI Honeypot Dashboard")

st.title("🛡️ AI-Enhanced Adaptive Honeypot Dashboard")

# Metric Placeholders
col1, col2, col3 = st.columns(3)
metrics = {
    "total_attacks": col1.empty(),
    "active_tarpits": col2.empty(),
    "proxied_sessions": col3.empty()
}

st.markdown("### Real-Time Attack Feed")
log_placeholder = st.empty()

def load_data():
    if not os.path.exists(LOG_FILE):
        return []
    
    data = []
    try:
        with open(LOG_FILE, "r") as f:
            for line in f:
                if line.strip():
                    try:
                        data.append(json.loads(line))
                    except:
                        pass
    except Exception as e:
        st.error(f"Error reading log file: {e}")
    return data

def render_dashboard():
    # Load Data
    events = load_data()
    df = pd.DataFrame(events) if events else pd.DataFrame()

    # Metrics
    if not df.empty:
        total = len(df)
        tarpit_count = len(df[df['action_taken'] == 'tarpit'])
        redirect_count = len(df[df['action_taken'].str.contains('redirect', na=False)])
        
        metrics["total_attacks"].metric("Total Attacks/Probes", total)
        metrics["active_tarpits"].metric("Tarpit Actions", tarpit_count)
        metrics["proxied_sessions"].metric("Proxied Sessions", redirect_count)

        # Recent Logs table
        log_placeholder.dataframe(df.tail(10)[['timestamp', 'src_ip', 'dst_port', 'type', 'action_taken', 'mitre_attack_technique']].sort_index(ascending=False))
    else:
        log_placeholder.info("Waiting for attack data...")

    # Auto-refresh
    time.sleep(2)
    st.rerun()

if __name__ == "__main__":
    render_dashboard()
