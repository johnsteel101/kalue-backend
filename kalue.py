# backend_kalue.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import json
import os
import hashlib

# ============================================
# CREATE FASTAPI APP
# ============================================
app = FastAPI(
    title="KALUE FIREWORKS API",
    description="Mfumo wa Ulinzi wa Mapato - Singida, Tanzania",
    version="3.0.0"
)

# CORS - Ruhusu frontend yoyote kuungana
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# DATA STORAGE
# ============================================
DATA_FILE = "kalue_data.json"

def get_default_data():
    return {
        "products": [
            {"id": "fw1", "name": "Rocket 100 Shot", "emoji": "🎇", "stock": 25, "price": 15000, "expiryDate": "2026-01-15", "branch": "Main", "barcode": "8901234567890", "minStockLevel": 5},
            {"id": "fw2", "name": "Sparklers Box", "emoji": "🧨", "stock": 8, "price": 5000, "expiryDate": "2026-12-20", "branch": "Main", "barcode": "8901234567891", "minStockLevel": 5},
            {"id": "fw3", "name": "Roman Candle", "emoji": "🎆", "stock": 3, "price": 12000, "expiryDate": "2026-01-10", "branch": "Main", "barcode": "8901234567892", "minStockLevel": 5},
            {"id": "fw4", "name": "Ground Spinner", "emoji": "💥", "stock": 0, "price": 3500, "expiryDate": "2025-11-30", "branch": "Main", "barcode": "8901234567893", "minStockLevel": 5},
            {"id": "fw5", "name": "Fountain", "emoji": "✨", "stock": 15, "price": 8000, "expiryDate": "2026-02-01", "branch": "Main", "barcode": "8901234567894", "minStockLevel": 5},
            {"id": "fw6", "name": "Pop-Its Pack", "emoji": "🔫", "stock": 45, "price": 2000, "expiryDate": "2026-03-15", "branch": "Main", "barcode": "8901234567895", "minStockLevel": 5},
        ],
        "sales": [],
        "employees": [
            {"id": "KAL-001", "fullName": "Admin KALUE", "phone": "0712345678", "position": "Manager", "branch": "Main", "joinDate": "2024-01-01", "shift": "Morning", "lastActive": datetime.now().isoformat(), "status": "online"},
            {"id": "KAL-002", "fullName": "John Mwangi", "phone": "0723456789", "position": "Sales Associate", "branch": "Main", "joinDate": "2024-01-15", "shift": "Evening", "lastActive": datetime.now().isoformat(), "status": "online"},
        ],
        "suppliers": [
            {"id": "sup1", "name": "Fireworks Ltd", "phone": "0765432100", "address": "Dar es Salaam", "products": "Rockets, Sparklers"},
            {"id": "sup2", "name": "Celebration Wholesale", "phone": "0745678901", "address": "Morogoro", "products": "Fountains"},
        ],
        "branches": [
            {"id": "main", "name": "KALUE Main", "location": "Singida CBD", "manager": "Admin KALUE"},
            {"id": "city", "name": "KALUE City Center", "location": "City Center, Singida", "manager": "John Mwangi"},
        ],
        "customers": [
            {"id": "c1", "name": "Peter Mushi", "phone": "0755123456", "totalPurchases": 450000, "purchaseCount": 12, "lastPurchase": "2025-05-15"},
        ],
        "audit_log": [],
        "recon_history": [],
        "next_product_id": 7,
        "next_sale_id": 6,
        "next_supplier_id": 3,
        "admin_credentials": {
            "email": "admin@kalue.com",
            "password_hash": hashlib.sha256("admin123".encode()).hexdigest()
        }
    }

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return get_default_data()

def save_data(data):
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    except:
        pass

data = load_data()

# ============================================
# AUTH ENDPOINTS
# ============================================
@app.post("/api/auth/admin/login")
async def admin_login(email: str, password: str):
    admin = data["admin_credentials"]
    if email == admin["email"] and hashlib.sha256(password.encode()).hexdigest() == admin["password_hash"]:
        return {"success": True, "user": {"email": email, "role": "admin", "name": "Admin KALUE"}}
    raise HTTPException(401, detail="Email au password si sahihi")

@app.post("/api/auth/employee/login")
async def employee_login(employee_id: str):
    for emp in data["employees"]:
        if emp["id"] == employee_id:
            return {"success": True, "user": {"employee_id": emp["id"], "name": emp["fullName"], "position": emp["position"], "role": "employee", "branch": emp["branch"]}}
    raise HTTPException(401, detail="Employee ID haijapatikana")

# ============================================
# SALES ENDPOINTS
# ============================================
@app.post("/api/mauzo/rekodi")
async def record_sale(productId: str, employeeId: str, branch: str, quantity: int, price: float, method: str):
    product = next((p for p in data["products"] if p["id"] == productId), None)
    if not product:
        raise HTTPException(404, detail="Bidhaa haijapatikana")
    if product["stock"] < quantity:
        raise HTTPException(400, detail=f"Hisa haitoshi! Imeangalia {product['stock']} tu")
    
    total = quantity * price
    new_sale = {
        "id": f"s{data['next_sale_id']}",
        "productId": productId,
        "productName": product["name"],
        "quantity": quantity,
        "price": price,
        "total": total,
        "method": method,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "employeeId": employeeId,
        "branch": branch
    }
    data["sales"].append(new_sale)
    data["next_sale_id"] += 1
    product["stock"] -= quantity
    save_data(data)
    return {"success": True, "sale_id": new_sale["id"]}

@app.get("/api/mauzo/historia")
async def get_sales_history(limit: int = 50):
    return list(reversed(data["sales"]))[:limit]

# ============================================
# PRODUCTS ENDPOINTS
# ============================================
@app.get("/api/hisa/bidhaa")
async def get_products():
    return data["products"]

@app.get("/api/hisa/tahadhari/hisa-chache")
async def get_low_stock():
    return [p for p in data["products"] if p["stock"] <= p.get("minStockLevel", 5)]

@app.patch("/api/hisa/sasisha/hisa/{product_id}")
async def update_stock(product_id: str, stock: int):
    product = next((p for p in data["products"] if p["id"] == product_id), None)
    if not product:
        raise HTTPException(404, detail="Bidhaa haijapatikana")
    product["stock"] = stock
    save_data(data)
    return {"success": True, "new_stock": stock}

# ============================================
# EMPLOYEES ENDPOINTS
# ============================================
@app.get("/api/wafanyakazi/wote")
async def get_all_employees():
    return {"wafanyakazi": data["employees"]}

# ============================================
# BRANCHES ENDPOINTS
# ============================================
@app.get("/api/matawi")
async def get_branches():
    return data["branches"]

# ============================================
# SUPPLIERS ENDPOINTS
# ============================================
@app.get("/api/wasambazaji")
async def get_suppliers():
    return data["suppliers"]

# ============================================
# DASHBOARD ENDPOINTS
# ============================================
@app.get("/api/dashibodi/takwimu")
async def get_dashboard_stats():
    today = datetime.now().strftime("%Y-%m-%d")
    mauzo_leo = 0
    for sale in data["sales"]:
        try:
            if sale["timestamp"].split()[0] == today:
                mauzo_leo += sale["total"]
        except:
            pass
    return {
        "mauzo_ya_leo": mauzo_leo,
        "jumla_ya_bidhaa": len(data["products"]),
        "tahadhari_za_hisa": len([p for p in data["products"] if p["stock"] <= p.get("minStockLevel", 5)]),
        "wafanyakazi_hai": len([e for e in data["employees"] if e.get("status") == "online"])
    }

@app.get("/api/dashibodi/ulinganisho")
async def get_sales_comparison():
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    mauzo_leo = 0
    mauzo_jana = 0
    for sale in data["sales"]:
        try:
            sale_date = sale["timestamp"].split()[0]
            if sale_date == today:
                mauzo_leo += sale["total"]
            elif sale_date == yesterday:
                mauzo_jana += sale["total"]
        except:
            pass
    asilimia = 0
    if mauzo_jana > 0:
        asilimia = ((mauzo_leo - mauzo_jana) / mauzo_jana) * 100
    return {"mauzo_leo": mauzo_leo, "mauzo_jana": mauzo_jana, "asilimia": asilimia}

# ============================================
# HEALTH CHECK
# ============================================
@app.get("/")
def root():
    return {"message": "KALUE FIREWORKS API inafanya kazi!", "status": "active"}

@app.get("/api/afya")
def health():
    return {"hali": "nzuri", "storage": "json"}

# ============================================
# RUN SERVER (RENDER COMPATIBLE)
# ============================================
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
