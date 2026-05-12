import hashlib
import json
import uuid
import random
import time
from pymongo import MongoClient

# 1. Connect
try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    db = client["scm_db"]
    bc_col = db["blockchain_collection"]
    users_col = db["users_collection"]
except Exception as e:
    print(f"MongoDB missing: {e}")
    exit(1)

# List of old manufacturers that we blindly assigned before
old_mfg = [
    "Sony", "Samsung", "Apple", "Dell", "HP", 
    "Lenovo", "Asus", "Acer", "Microsoft", "Panasonic", 
    "LG", "Toshiba", "Philips", "Nvidia", "Intel", 
    "AMD", "Qualcomm", "Broadcom", "Texas Instruments", "Micron", 
    "TSMC", "Foxconn", "Pegatron", "Quanta", "Compal"
]

# Our new correctly categorized manufacturers
new_mfg_map = {
    "Electronics": ["Sony", "Samsung", "Apple", "Dell", "Intel"],
    "Pharmaceuticals": ["Pfizer", "Johnson & Johnson", "Novartis", "Roche", "Merck"],
    "Automotive": ["Toyota", "Ford", "Tesla", "Volkswagen", "Honda"],
    "Textiles": ["Nike", "Adidas", "Zara", "H&M", "Levi's"],
    "Food & Bev": ["Coca-Cola", "PepsiCo", "Nestle", "Kraft Heinz", "General Mills"]
}

# Flatten list for mapping index to index
new_mfg_list = []
for m_list in new_mfg_map.values():
    new_mfg_list.extend(m_list)

# 2. Rename the generic tech users to industry-specific users
rename_lookup = {}
for i in range(min(len(old_mfg), len(new_mfg_list))):
    rename_lookup[old_mfg[i]] = new_mfg_list[i]

for old_name, new_name in rename_lookup.items():
    if old_name != new_name:
        users_col.update_one({"username": old_name, "role": "Manufacturer"}, {"$set": {"username": new_name}})

# Let's get actual retailers from DB
retailers = [u["username"] for u in users_col.find({"role": "Retailer"}) if u["username"] != "admin"]

# 3. Product context dictionaries
product_names = {
    "Sony": ["PS5 Consoles", "Bravia TVs", "Alpha Cameras"],
    "Samsung": ["Galaxy S24 Series", "OLED Monitors", "Memory Chips (SSD)"],
    "Apple": ["iPhone 15 Pro", "MacBook Air M3", "iPad Pro shipments"],
    "Dell": ["XPS Laptops", "PowerEdge Servers", "Ultrawide Monitors"],
    "Intel": ["Core i9 Processors", "Xeon Server Chips", "Arc GPUs"],
    
    "Pfizer": ["COVID-19 Vaccines", "Antibiotics Bulk", "Cardiovascular Meds"],
    "Johnson & Johnson": ["Tylenol Shipments", "Surgical Equipment", "Band-Aids Bulk"],
    "Novartis": ["Oncology Drugs", "Immunology Serums", "Generic Prescription"],
    "Roche": ["Diagnostics Kits", "Diabetic Monitoring", "Cancer Therapeutics"],
    "Merck": ["Vaccine Vials", "Animal Health Meds", "Diabetes Treatments"],
    
    "Toyota": ["Corolla Parts", "Hybrid Engines", "Tacoma Chassis"],
    "Ford": ["F-150 Engines", "Transmission Modules", "Mustang Mach-E Parts"],
    "Tesla": ["Model 3 Batteries", "Supercharger Parts", "Cybertruck Panels"],
    "Volkswagen": ["ID.4 Electric Engines", "Golf GTI Parts", "Chassis Components"],
    "Honda": ["Civic Transmissions", "CR-V Engine Blocks", "Motorcycle Parts"],
    
    "Nike": ["Air Force 1s Bulk", "Dri-FIT Shirts", "Athletic Shorts Pallets"],
    "Adidas": ["Ultraboost Shoes", "Tracksuits Bulk", "Soccer Cleats"],
    "Zara": ["Fast Fashion Jackets", "Denim Jeans Bulk", "Summer Dresses"],
    "H&M": ["Basic Tees Pallets", "Winter Coats Bulk", "Knitwear Shipments"],
    "Levi's": ["501 Original Jeans", "Denim Trucker Jackets", "Cotton Shirts"],
    
    "Coca-Cola": ["Diet Coke Pallets", "Sprite Bulk", "Dasani Water Cases"],
    "PepsiCo": ["Pepsi Max Pallets", "Lay's Chips Bulk", "Gatorade Shipments"],
    "Nestle": ["Nespresso Pods", "KitKat Bulk", "Gerber Baby Food"],
    "Kraft Heinz": ["Heinz Ketchup Pallets", "Mac & Cheese Bulk", "Kraft Singles"],
    "General Mills": ["Cheerios Pallets", "Cinnamon Toast Crunch", "Nature Valley Bars"],
}

# 4. Wipe and Reset Blockchain
bc_col.delete_many({})
chain = []

def hash_block(block):
    clean_block = {k: v for k, v in block.items() if k != "_id"}
    return hashlib.sha256(json.dumps(clean_block, sort_keys=True).encode()).hexdigest()

def add_block(data, prev_hash):
    block = {
        "index": len(chain) + 1,
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data": data,
        "prev_hash": prev_hash
    }
    block["hash"] = hash_block(block)
    chain.append(block)
    return block["hash"]

last_hash = add_block({"msg": "start"}, "0")

# Geographic references
countries = ["United States", "Canada", "Germany", "Japan", "United Kingdom", "India"]
states_map = {
    "United States": ["California", "Texas", "New York", "Florida"],
    "Canada": ["Ontario", "Quebec", "British Columbia"],
    "Germany": ["Bavaria", "Hesse", "Berlin"],
    "Japan": ["Tokyo", "Osaka", "Kyoto"],
    "United Kingdom": ["England", "Scotland", "Wales"],
    "India": ["Maharashtra", "Karnataka", "Delhi", "Gujarat"]
}

statuses = ["Shipped", "In Transit", "Delivered", "Customs Hold"]
payments = ["Paid", "Pending", "Overdue"]

print(f"Distributing 200 properly curated blocks globally...")

for i in range(1, 201):
    # Pick a random category
    category = random.choice(list(new_mfg_map.keys()))
    # Pick a company in that category
    supplier = random.choice(new_mfg_map[category])
    buyer = random.choice(retailers)
    
    # Pick appropriate product
    product_name = random.choice(product_names[supplier])
    
    pid = "P-" + str(uuid.uuid4())[:8]
    
    orig_country = random.choice(countries)
    orig_state = random.choice(states_map[orig_country])
    
    dest_country = random.choice(countries)
    dest_state = random.choice(states_map[dest_country])
    
    status = random.choice(statuses)
    
    product_data = {
        "type": "CREATE",
        "product_id": pid,
        "product_name": product_name,
        "category": category,
        "supplier": supplier,
        "buyer": buyer,
        "quantity": random.randint(10, 1000),
        "amount": round(random.uniform(500.0, 50000.0), 2),
        "origin_country": orig_country,
        "origin_state": orig_state,
        "country": dest_country,
        "state": dest_state,
        "status": status,
        "payment": random.choice(payments),
        "history": []
    }
    
    if status in ["In Transit", "Delivered", "Customs Hold"]:
        update_time = time.strftime("%Y-%m-%d %H:%M:%S")
        update = {
            "type": "UPDATE",
            "product_id": pid,
            "status": status,
            "location": f"Distribution Center {random.randint(1,99)}",
            "updated_by": supplier if random.random() > 0.5 else buyer,
            "time": update_time
        }
        product_data["history"].append(update)
        
    last_hash = add_block(product_data, last_hash)

# Save to Mongo
bc_col.insert_many(chain)
print("Contextual seeding complete!")
