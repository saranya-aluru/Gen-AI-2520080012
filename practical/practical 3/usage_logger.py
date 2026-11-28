import os
import time
from datetime import datetime, timezone

from pymongo import MongoClient
from pymongo.errors import PyMongoError


class UsageLogger:

    def __init__(self):
        mongo_uri = os.getenv("MONGODB_URI")

        if not mongo_uri:
            raise ValueError("MONGODB_URI not found in .env")

        self.client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
            socketTimeoutMS=10000,
            retryWrites=True
        )

        self.collection = None
        try:
            # Check that MongoDB is reachable before enabling writes.
            self.client.admin.command("ping")
            self.collection = self.client["llm_monitoring"]["api_usage"]
        except PyMongoError as error:
            self.client.close()
            self.client = None
            print(f"Warning: MongoDB is unavailable; usage will not be saved: {error}")

    def log_call(self, record):
        if self.collection is None:
            return False

        record["timestamp"] = datetime.now(timezone.utc)

        for attempt in range(3):
            try:
                self.collection.insert_one(record)
                print("Usage details saved to MongoDB.")
                return True

            except PyMongoError as error:
                print(
                    f"MongoDB write attempt {attempt + 1} failed: {error}"
                )

                if attempt < 2:
                    time.sleep(2 ** attempt)

        print("Warning: usage record could not be saved.")
        return False

    def close(self):
        if self.client is not None:
            self.client.close()
