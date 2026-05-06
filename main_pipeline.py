import os
import subprocess
import time
import pandas as pd
from pymongo import MongoClient
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
from dotenv import load_dotenv
import asyncio
import sys
# --- Fix for Windows Jupyter/ZMQ asyncio issue ---
if sys.platform == 'win32':
   asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
import drive_access
import mailer

load_dotenv()
TARGET_MONTH = '2026-04'

# ==========================================
# 🛠️ DEBUG / TESTING OVERRIDES
# Set these to test sending to ONE person.
# Leave them empty ("") for production run.
# ==========================================
DEBUG_TEST_ROLE = "ZBM"  # Options: "ZBM", "ABM", or leave empty ""
DEBUG_TEST_NAME = "Dinesh Naik"  # Example: "Sunil Lingade"
DEBUG_TEST_EMAIL = "phani.krishna@empover.com"
# ==========================================

def run_notebook(notebook_path):
    print(f"⚙️ Running Notebook: {notebook_path}...")
    try:
        # Fixed: Added encoding='utf-8' for Windows compatibility
        with open(notebook_path, "r", encoding="utf-8") as f:
            nb = nbformat.read(f, as_version=4)
        ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
        ep.preprocess(nb, {'metadata': {'path': './'}})
        print(f"✅ Finished Notebook: {notebook_path}")
    except Exception as e:
        print(f"❌ Error running {notebook_path}: {e}")

def update_mongodb_leaders():
    print(f"💾 Storing unique ABMs and ZBMs for {TARGET_MONTH} in MongoDB...")
    try:
        abm_df = pd.read_csv('ABM_Monthly_KPIs.csv')
        zbm_df = pd.read_csv('ZBM_Monthly_KPIs.csv')
        
        abms = abm_df[abm_df['Year_Month'] == TARGET_MONTH]['ABM'].unique().tolist()
        zbms = zbm_df[zbm_df['Year_Month'] == TARGET_MONTH]['ZBM'].unique().tolist()
        
        uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        db = client["chatbot"]
        
        db["ABMs"].delete_many({})
        db["ZBMs"].delete_many({})
        
        if abms: db["ABMs"].insert_many([{"name": str(x)} for x in abms if str(x) != 'nan'])
        if zbms: db["ZBMs"].insert_many([{"name": str(x)} for x in zbms if str(x) != 'nan'])
        
        print(f"✅ Stored {len(abms)} ABMs and {len(zbms)} ZBMs.")
        return abms, zbms
    except Exception as e:
        print(f"❌ Error updating MongoDB: {e}")
        return [], []

def start_streamlit(script_name):
    print(f"🌐 Starting Streamlit server for {script_name}...")
    process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", script_name, "--server.headless", "true"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(8)
    return process

def main():
    print("="*60)
    print("🚀 STARTING FULL REPORT AUTOMATION PIPELINE")
    print("="*60)

    # 1. Download
    if not drive_access.download_data(): return

    # 2. Execute notebooks
    notebooks = [
        "python_analysis_KPI_ABM.ipynb", 
        "python_analysis_KPI_ZBM.ipynb", 
        "python_analysis_6th_Insight_ABM.ipynb", 
        "python_analysis_6th_Insight.ipynb"
    ]
    for nb in notebooks:
        run_notebook(nb)

    # 3. MongoDB Sync
    abms, zbms = update_mongodb_leaders()

    # --- ZBM LOGIC ---
    if DEBUG_TEST_ROLE == "ZBM" and DEBUG_TEST_NAME:
        print(f"\n================== DEBUG MODE: SINGLE ZBM ({DEBUG_TEST_NAME}) ==================")
        zbm_process = start_streamlit("zbm_dashboard.py")
        try:
            mailer.process_leader(target_name=DEBUG_TEST_NAME, role_type="ZBM", receiver_email=DEBUG_TEST_EMAIL)
        finally:
            zbm_process.terminate()
            
    elif not DEBUG_TEST_ROLE: # Run normally if not in debug
        print("\n================== ZBM REPORTS ==================")
        zbm_process = start_streamlit("zbm_dashboard.py")
        try:
            print("\n📧 Dispatching ZBM Emails...")
            for zbm in zbms:
                if str(zbm).strip().lower() == "nan": continue
                mailer.process_leader(target_name=zbm, role_type="ZBM", receiver_email="phani.krishna@empover.com")
                time.sleep(2)
        finally:
            print("🛑 Shutting down ZBM Streamlit...")
            zbm_process.terminate()

    # --- ABM LOGIC ---
    if DEBUG_TEST_ROLE == "ABM" and DEBUG_TEST_NAME:
        print(f"\n================== DEBUG MODE: SINGLE ABM ({DEBUG_TEST_NAME}) ==================")
        abm_process = start_streamlit("abm_dashboard.py")
        try:
            mailer.process_leader(target_name=DEBUG_TEST_NAME, role_type="ABM", receiver_email=DEBUG_TEST_EMAIL)
        finally:
            abm_process.terminate()
            
    elif not DEBUG_TEST_ROLE: # Run normally if not in debug
        print("\n================== ABM REPORTS ==================")
        abm_process = start_streamlit("abm_dashboard.py")
        try:
            print("\n📧 Dispatching ABM Emails...")
            for abm in abms:
                if str(abm).strip().lower() == "nan": continue
                mailer.process_leader(target_name=abm, role_type="ABM", receiver_email="phani.krishna@empover.com")
                time.sleep(2)
        finally:
            print("🛑 Shutting down ABM Streamlit...")
            abm_process.terminate()

    print("\n🎉 ALL PIPELINES AND EMAILS COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    main()
