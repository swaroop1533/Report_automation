import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

def setup_min_count():
    uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.server_info()
        
        db = client["chatbot"]
        collection = db["Min_Count"]

        # workday_min_visits
        collection.update_one(
            {"setting_name": "workday_min_visits"},
            {"$set": {"min_count": 2}},
            upsert=True
        )
        print("✅ Configured 'workday_min_visits' to 2.")
            
        # workday_adherence_percentage
        collection.update_one(
            {"setting_name": "workday_adherence_percentage"},
            {"$set": {"percentage": 80}},
            upsert=True
        )
        print("✅ Configured 'workday_adherence_percentage' to 80.")
            
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB. Error: {e}")

if __name__ == "__main__":
    setup_min_count()
