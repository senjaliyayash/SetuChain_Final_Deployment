import hashlib
import json
import time
from pymongo import MongoClient

class Blockchain:

    def __init__(self):
        try:
            self.client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
            self.db = self.client["scm_db"]
            self.bc_col = self.db["blockchain_collection"]
            self.chain = self.load_chain()
        except:
            print("MongoDB unavailable, falling back to empty chain.")
            self.chain = []

        if len(self.chain) == 0:
            self.create_block({"msg": "start"}, "0")

    def create_block(self, data, prev_hash):

        block = {
            "index": len(self.chain) + 1,
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "data": data,
            "prev_hash": prev_hash
        }

        block["hash"] = self.hash(block)

        self.chain.append(block)
        self.save_chain()

        return block

    def hash(self, block):
        # Remove MongoDB specific internal _id before hashing for clean hash consistency
        clean_block = {k: v for k, v in block.items() if k != "_id"}
        return hashlib.sha256(json.dumps(clean_block, sort_keys=True).encode()).hexdigest()

    def get_last(self):
        return self.chain[-1]

    def add_block(self, data):
        # Ensure a history array exists for origin blocks
        if "history" not in data:
            data["history"] = []
        return self.create_block(data, self.get_last()["hash"])

    def update_sub_block(self, pid, update_data):
        # Look for the origin block
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        update_data["time"] = timestamp
        
        for block in self.chain:
            if block["data"].get("product_id") == pid:
                if "history" not in block["data"]:
                    block["data"]["history"] = []
                
                # We optionally update the top-level status/location for quick reading
                if "status" in update_data:
                    block["data"]["status"] = update_data["status"]
                if "location" in update_data:
                    block["data"]["location"] = update_data["location"]
                    
                block["data"]["history"].append(update_data)
                self.save_chain()
                return True
        return False

    def save_chain(self):
        # MongoDB native save operations: Wipe and replace since the state manages sequence
        self.bc_col.delete_many({})
        # drop internal ObjectIDs briefly
        clean_chain = []
        for x in self.chain:
            c = {k:v for k,v in x.items() if k != "_id"}
            clean_chain.append(c)
            
        if clean_chain:
            self.bc_col.insert_many(clean_chain)
            # Fetch latest IDs
            self.chain = list(self.bc_col.find().sort("index", 1))

    def load_chain(self):
        try:
            return list(self.bc_col.find().sort("index", 1))
        except:
            return []