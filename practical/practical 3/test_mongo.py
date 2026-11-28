
import os

from dotenv import load_dotenv
from pymongo import MongoClient


def main():
    load_dotenv()
    mongo_uri = os.getenv("MONGODB_URI")

    if not mongo_uri:
        raise ValueError("MONGODB_URI not found in .env")

    client = MongoClient(
        mongo_uri,
        serverSelectionTimeoutMS=10000
    )

    try:
        # Test the connection before attempting an insert.
        client.admin.command("ping")
        print("MongoDB Atlas connected successfully!")

        collection = client["llm_monitoring"]["api_usage"]
        test_record = {
            "provider": "Test",
            "model": "test-model",
            "input_tokens": 10,
            "output_tokens": 20,
            "total_tokens": 30,
            "latency_ms": 450,
            "estimated_cost_usd": 0.0,
            "status": "success"
        }

        result = collection.insert_one(test_record)
        print("Test record inserted successfully!")
        print("Document ID:", result.inserted_id)
    finally:
        client.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("MongoDB connection failed!")
        print(error)
