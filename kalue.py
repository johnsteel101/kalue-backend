# backend_kalue.py
# KALUE FIREWORKS BACKEND - Complete integration with frontend
# Run with: python backend_kalue.py

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json
import os
import hashlib
import uuid
from pathlib import Path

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
# DATA STORAGE (JSON file)
# ============================================
DATA_FILE = "kalue_data.json"

def get_default_data():
    """Default data when file doesn't exist"""
    now = datetime.now()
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
            {"id": "KAL-001", "fullName": "Admin KALUE", "phone": "0712345678", "position": "Manager", "branch": "Main", "joinDate": "2024-01-01", "shift": "Morning", "lastActive": now.isoformat(), "status": "online"},
            {"id": "KAL-002", "fullName": "John Mwangi", "phone": "0723456789", "position": "Sales Associate", "branch": "Main", "joinDate": "2024-01-15", "shift": "Evening", "lastActive": now.isoformat(), "status": "online"},
            {"id": "KAL-003", "fullName": "Mary Peter", "phone": "0734567890", "position": "Cashier", "branch": "City Center", "joinDate": "2024-02-01", "shift": "Morning", "lastActive": (now - timedelta(hours=1)).isoformat(), "status": "idle"},
        ],
        "suppliers": [
            {"id": "sup1", "name": "Fireworks Ltd", "phone": "0765432100", "address": "Dar es Salaam", "products": "Rockets, Sparklers, Roman Candles"},
            {"id": "sup2", "name": "Celebration Wholesale", "phone": "0745678901", "address": "Morogoro", "products": "Fountains, Ground Spinners"},
            {"id": "sup3", "name": "Festival Supplies", "phone": "0756789012", "address": "Dodoma", "products": "Pop-Its, Sparklers"},
        ],
        "branches": [
            {"id": "main", "name": "KALUE Main", "location": "Singida CBD", "manager": "Admin KALUE"},
            {"id": "city", "name": "KALUE City Center", "location": "City Center, Singida", "manager": "John Mwangi"},
            {"id": "mkwawa", "name": "KALUE Mkwawa", "location": "Mkwawa Street", "manager": "Mary Peter"},
        ],
        "customers": [
            {"id": "c1", "name": "Peter Mushi", "phone": "0755123456", "totalPurchases": 450000, "purchaseCount": 12, "lastPurchase": "2025-05-15"},
            {"id": "c2", "name": "Jane John", "phone": "0765234567", "totalPurchases": 280000, "purchaseCount": 8, "lastPurchase": "2025-05-10"},
            {"id": "c3", "name": "Ali Hassan", "phone": "0775345678", "totalPurchases": 150000, "purchaseCount": 5, "lastPurchase": "2025-05-05"},
        ],
        "audit_log": [],
        "recon_history": [],
        "next_product_id": 7,
        "next_sale_id": 6,
        "next_supplier_id": 4,
        "admin_credentials": {
            "email": "admin@kalue.com",
            "password_hash": hashlib.sha256("admin123".encode()).hexdigest()
        }
    }

def load_data():
    """Load all data from JSON file"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading data: {e}")
    return get_default_data()

def save_data(data):
    """Save all data to JSON file"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    except Exception as e:
        print(f"Error saving data: {e}")

# Load data once at startup
data = load_data()

# ============================================
# HELPER FUNCTIONS
# ============================================
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_password(plain_password) == hashed_password

def add_audit_log(type_: str, message: str, icon: str = "fa-info-circle", user: str = None):
    """Add entry to audit log"""
    audit_entry = {
        "type": type_,
        "message": message,
        "icon": icon,
        "user": user or "System",
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ts": datetime.now().timestamp()
    }
    data["audit_log"].insert(0, audit_entry)
    if len(data["audit_log"]) > 200:
        data["audit_log"] = data["audit_log"][:200]
    save_data(data)

# ============================================
# PYDANTIC MODELS
# ============================================
class AdminLogin(BaseModel):
    email: str
    password: str

class EmployeeLogin(BaseModel):
    employee_id: str

class EmployeeRegister(BaseModel):
    jina_kamili: str
    simu: str
    nafasi: str
    tawi: str
    shifta: str = "Morning"

class SaleRecord(BaseModel):
    productId: str
    employeeId: str
    branch: str
    quantity: int
    price: float
    method: str

class ProductAdd(BaseModel):
    name: str
    emoji: str = "🎆"
    stock: int
    price: float
    expiryDate: str
    branch: str = "Main"
    barcode: str = None
    minStockLevel: int = 5

class SupplierAdd(BaseModel):
    name: str
    phone: str
    address: str
    products: str

class CustomerAdd(BaseModel):
    name: str
    phone: str

class UpdateStock(BaseModel):
    stock: int

# ============================================
# AUTH ENDPOINTS
# ============================================
@app.post("/api/auth/admin/login")
async def admin_login(login: AdminLogin):
    """Admin login"""
    admin = data["admin_credentials"]
    if login.email == admin["email"] and verify_password(login.password, admin["password_hash"]):
        add_audit_log("login", f"Admin {login.email} ameingia mfumoni", "fa-sign-in-alt", "Admin")
        return {
            "success": True,
            "user": {"email": login.email, "role": "admin", "name": "Admin KALUE"}
        }
    raise HTTPException(401, detail="Email au password si sahihi")

@app.post("/api/auth/employee/login")
async def employee_login(login: EmployeeLogin):
    """Employee login using Employee ID"""
    for emp in data["employees"]:
        if emp["id"] == login.employee_id:
            add_audit_log("login", f"{emp['fullName']} ameingia mfumoni ({emp['branch']})", "fa-sign-in-alt", emp["fullName"])
            return {
                "success": True,
                "user": {
                    "employee_id": emp["id"],
                    "name": emp["fullName"],
                    "position": emp["position"],
                    "role": "employee",
                    "branch": emp["branch"]
                }
            }
    raise HTTPException(401, detail="Employee ID haijapatikana")

@app.post("/api/auth/employee/register")
async def register_employee(reg: EmployeeRegister):
    """Register a new employee"""
    # Generate employee ID
    existing_ids = [e["id"] for e in data["employees"]]
    max_num = 0
    for eid in existing_ids:
        if eid.startswith("KAL-"):
            try:
                num = int(eid.split("-")[1])
                if num > max_num:
                    max_num = num
            except:
                pass
    new_id = f"KAL-{str(max_num + 1).zfill(3)}"
    
    new_employee = {
        "id": new_id,
        "fullName": reg.jina_kamili,
        "phone": reg.simu,
        "position": reg.nafasi,
        "branch": reg.tawi,
        "joinDate": datetime.now().strftime("%Y-%m-%d"),
        "shift": reg.shifta,
        "lastActive": datetime.now().isoformat(),
        "status": "online"
    }
    data["employees"].append(new_employee)
    save_data(data)
    add_audit_log("register", f"Mfanyakazi mpya amesajiliwa: {reg.jina_kamili} ({new_id})", "fa-user-plus", "System")
    
    return {"success": True, "employee_id": new_id, "message": f"Mfanyakazi {reg.jina_kamili} amesajiliwa"}

# ============================================
# SALES ENDPOINTS
# ============================================
@app.post("/api/mauzo/rekodi")
async def record_sale(sale: SaleRecord):
    """Record a new sale - updates stock automatically"""
    print(f"📝 Recording sale: Product {sale.productId}, Qty: {sale.quantity}")
    
    # Find product
    product = None
    for p in data["products"]:
        if p["id"] == sale.productId:
            product = p
            break
    
    if not product:
        raise HTTPException(404, detail="Bidhaa haijapatikana")
    
    if product["stock"] < sale.quantity:
        raise HTTPException(400, detail=f"Hisa haitoshi! Imeangalia {product['stock']} tu")
    
    total = sale.quantity * sale.price
    
    # Create sale record
    new_sale = {
        "id": f"s{data['next_sale_id']}",
        "productId": sale.productId,
        "productName": product["name"],
        "quantity": sale.quantity,
        "price": sale.price,
        "total": total,
        "method": sale.method,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "employeeId": sale.employeeId,
        "branch": sale.branch
    }
    data["sales"].append(new_sale)
    data["next_sale_id"] += 1
    
    # Update stock
    product["stock"] -= sale.quantity
    
    save_data(data)
    add_audit_log("sale", f"Mauzo: {sale.quantity}x {product['name']} — TSh {total:,.0f} ({sale.method})", "fa-cash-register", sale.employeeId)
    
    return {"success": True, "sale_id": new_sale["id"], "message": f"Mauzo ya {product['name']} yamehifadhiwa"}

@app.get("/api/mauzo/historia")
async def get_sales_history(limit: int = 50):
    """Get recent sales history"""
    return list(reversed(data["sales"]))[:limit]

# ============================================
# PRODUCTS ENDPOINTS
# ============================================
@app.get("/api/hisa/bidhaa")
async def get_products():
    """Get all products"""
    return data["products"]

@app.post("/api/hisa/bidhaa")
async def add_product(product: ProductAdd):
    """Add a new product"""
    new_id = f"fw{data['next_product_id']}"
    barcode = product.barcode or str(hashlib.md5(product.name.encode()).hexdigest())[:13]
    
    new_product = {
        "id": new_id,
        "name": product.name,
        "emoji": product.emoji,
        "stock": product.stock,
        "price": product.price,
        "expiryDate": product.expiryDate,
        "branch": product.branch,
        "barcode": barcode,
        "minStockLevel": product.minStockLevel
    }
    data["products"].append(new_product)
    data["next_product_id"] += 1
    save_data(data)
    add_audit_log("edit", f"Bidhaa mpya imeongezwa: {product.name} (hisa: {product.stock})", "fa-box", "Admin")
    
    return {"success": True, "product": new_product}

@app.patch("/api/hisa/sasisha/hisa/{product_id}")
async def update_stock(product_id: str, stock_update: UpdateStock, employee_id: str = "System"):
    """Update product stock"""
    product = next((p for p in data["products"] if p["id"] == product_id), None)
    if not product:
        raise HTTPException(404, detail="Bidhaa haijapatikana")
    
    old_stock = product["stock"]
    product["stock"] = stock_update.stock
    save_data(data)
    
    add_audit_log("edit", f"Hisa ya {product['name']} imesasishwa kutoka {old_stock} hadi {stock_update.stock}", "fa-boxes", employee_id)
    
    return {
        "success": True,
        "message": f"Hisa ya '{product['name']}' imesasishwa",
        "old_stock": old_stock,
        "new_stock": stock_update.stock
    }

@app.delete("/api/hisa/bidhaa/{product_id}")
async def delete_product(product_id: str):
    """Delete a product"""
    for i, p in enumerate(data["products"]):
        if p["id"] == product_id:
            deleted = data["products"].pop(i)
            save_data(data)
            add_audit_log("delete", f"Bidhaa {deleted['name']} imefutwa", "fa-trash", "Admin")
            return {"success": True, "message": f"Bidhaa '{deleted['name']}' imefutwa"}
    raise HTTPException(404, detail="Bidhaa haijapatikana")

@app.get("/api/hisa/tahadhari/hisa-chache")
async def get_low_stock():
    """Get products with low stock"""
    low_stock = [p for p in data["products"] if p["stock"] <= p.get("minStockLevel", 5)]
    return low_stock

# ============================================
# EMPLOYEES ENDPOINTS
# ============================================
@app.get("/api/wafanyakazi/wote")
async def get_all_employees():
    """Get all employees"""
    return {"wafanyakazi": data["employees"]}

@app.delete("/api/wafanyakazi/{employee_id}")
async def delete_employee(employee_id: str):
    """Delete an employee"""
    if employee_id == "KAL-001":
        raise HTTPException(403, detail="Huwezi kufuta Admin!")
    
    for i, e in enumerate(data["employees"]):
        if e["id"] == employee_id:
            deleted = data["employees"].pop(i)
            save_data(data)
            add_audit_log("delete", f"Mfanyakazi {deleted['fullName']} amefutwa", "fa-user-times", "Admin")
            return {"success": True, "message": f"Mfanyakazi '{deleted['fullName']}' amefutwa"}
    raise HTTPException(404, detail="Mfanyakazi hajapatikana")

@app.post("/api/wafanyakazi/status")
async def update_employee_status(employee_id: str, status: str):
    """Update employee status (online/idle/offline)"""
    for e in data["employees"]:
        if e["id"] == employee_id:
            e["status"] = status
            e["lastActive"] = datetime.now().isoformat()
            save_data(data)
            return {"success": True}
    raise HTTPException(404, detail="Mfanyakazi hajapatikana")

# ============================================
# BRANCHES ENDPOINTS
# ============================================
@app.get("/api/matawi")
async def get_branches():
    """Get all branches"""
    return data["branches"]

# ============================================
# SUPPLIERS ENDPOINTS
# ============================================
@app.get("/api/wasambazaji")
async def get_suppliers():
    """Get all suppliers"""
    return data["suppliers"]

@app.post("/api/wasambazaji")
async def add_supplier(supplier: SupplierAdd):
    """Add a new supplier"""
    new_id = f"sup{data['next_supplier_id']}"
    new_supplier = {
        "id": new_id,
        "name": supplier.name,
        "phone": supplier.phone,
        "address": supplier.address,
        "products": supplier.products
    }
    data["suppliers"].append(new_supplier)
    data["next_supplier_id"] += 1
    save_data(data)
    add_audit_log("edit", f"Msambazaji mpya: {supplier.name}", "fa-truck", "Admin")
    
    return {"success": True, "supplier": new_supplier}

@app.delete("/api/wasambazaji/{supplier_id}")
async def delete_supplier(supplier_id: str):
    """Delete a supplier"""
    for i, s in enumerate(data["suppliers"]):
        if s["id"] == supplier_id:
            deleted = data["suppliers"].pop(i)
            save_data(data)
            add_audit_log("delete", f"Msambazaji {deleted['name']} amefutwa", "fa-trash", "Admin")
            return {"success": True, "message": f"Msambazaji '{deleted['name']}' amefutwa"}
    raise HTTPException(404, detail="Msambazaji hajapatikana")

# ============================================
# CUSTOMERS / LOYALTY ENDPOINTS
# ============================================
@app.get("/api/wateja")
async def get_customers():
    """Get all customers"""
    return data["customers"]

@app.post("/api/wateja")
async def add_customer(customer: CustomerAdd):
    """Add a new customer"""
    new_id = f"c{len(data['customers']) + 1}"
    new_customer = {
        "id": new_id,
        "name": customer.name,
        "phone": customer.phone,
        "totalPurchases": 0,
        "purchaseCount": 0,
        "lastPurchase": datetime.now().strftime("%Y-%m-%d")
    }
    data["customers"].append(new_customer)
    save_data(data)
    add_audit_log("edit", f"Mteja mpya: {customer.name}", "fa-user-plus", "System")
    
    return {"success": True, "customer": new_customer}

@app.delete("/api/wateja/{customer_id}")
async def delete_customer(customer_id: str):
    """Delete a customer"""
    for i, c in enumerate(data["customers"]):
        if c["id"] == customer_id:
            deleted = data["customers"].pop(i)
            save_data(data)
            return {"success": True, "message": f"Mteja '{deleted['name']}' amefutwa"}
    raise HTTPException(404, detail="Mteja hajapatikana")

# ============================================
# DASHBOARD ENDPOINTS
# ============================================
@app.get("/api/dashibodi/takwimu")
async def get_dashboard_stats():
    """Get dashboard statistics"""
    today = datetime.now().strftime("%Y-%m-%d")
    mauzo_leo = 0
    for sale in data["sales"]:
        try:
            sale_date = sale["timestamp"].split()[0]
            if sale_date == today:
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
    """Get sales comparison (today vs yesterday)"""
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

@app.get("/api/dashibodi/mwenendo")
async def get_trend(siku: int = 7):
    """Get sales trend for last N days"""
    trend = []
    for i in range(siku - 1, -1, -1):
        date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        total = 0
        for sale in data["sales"]:
            try:
                sale_date = sale["timestamp"].split()[0]
                if sale_date == date:
                    total += sale["total"]
            except:
                pass
        trend.append({"tarehe": date, "jumla": total})
    return trend

# ============================================
# AUDIT LOG ENDPOINTS
# ============================================
@app.get("/api/audit")
async def get_audit_log(limit: int = 50):
    """Get audit log"""
    return data["audit_log"][:limit]

@app.delete("/api/audit")
async def clear_audit_log():
    """Clear audit log (admin only)"""
    data["audit_log"] = []
    save_data(data)
    add_audit_log("clear", "Audit log imefutwa", "fa-trash", "Admin")
    return {"success": True, "message": "Audit log imefutwa"}

# ============================================
# RECONCILIATION ENDPOINTS
# ============================================
@app.get("/api/reconciliation/expected")
async def get_expected_cash():
    """Get expected cash for today"""
    today = datetime.now().strftime("%Y-%m-%d")
    expected = 0
    for sale in data["sales"]:
        try:
            sale_date = sale["timestamp"].split()[0]
            if sale_date == today and sale.get("method") == "Cash":
                expected += sale["total"]
        except:
            pass
    return {"expected_cash": expected}

@app.post("/api/reconciliation")
async def add_reconciliation(actual_cash: float, note: str = "", user: str = "System"):
    """Add a cash reconciliation record"""
    today = datetime.now().strftime("%Y-%m-%d")
    expected = 0
    for sale in data["sales"]:
        try:
            sale_date = sale["timestamp"].split()[0]
            if sale_date == today and sale.get("method") == "Cash":
                expected += sale["total"]
        except:
            pass
    
    diff = actual_cash - expected
    matched = abs(diff) < 100
    
    rec = {
        "id": f"rec{len(data['recon_history']) + 1}",
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "expected": expected,
        "actual": actual_cash,
        "diff": diff,
        "matched": matched,
        "note": note,
        "user": user
    }
    data["recon_history"].insert(0, rec)
    if len(data["recon_history"]) > 50:
        data["recon_history"] = data["recon_history"][:50]
    save_data(data)
    
    add_audit_log("reconcile", f"Ulinganishaji: Inayotarajiwa TSh {expected:,.0f} | Halisi TSh {actual_cash:,.0f} | Tofauti TSh {diff:,.0f}", "fa-balance-scale", user)
    
    return {"success": True, "reconciliation": rec}

@app.get("/api/reconciliation/history")
async def get_reconciliation_history():
    """Get reconciliation history"""
    return data["recon_history"]

# ============================================
# HEALTH CHECK
# ============================================
@app.get("/")
def root():
    return {
        "message": "KALUE FIREWORKS API inafanya kazi!",
        "status": "active",
        "version": "3.0.0",
        "data_file": DATA_FILE,
        "stats": {
            "products": len(data["products"]),
            "sales": len(data["sales"]),
            "employees": len(data["employees"]),
            "customers": len(data["customers"])
        }
    }

@app.get("/api/afya")
def health():
    return {"hali": "nzuri", "storage": "json", "data_file": DATA_FILE, "timestamp": datetime.now().isoformat()}

# ============================================
# RUN SERVER
# ============================================
if __name__ == "__main__":
    import uvicorn
    print("=" * 70)
    print("🎆 KALUE FIREWORKS BACKEND v3.0 - Complete Integration")
    print("=" * 70)
    print("📍 Server: http://localhost:8000")
    print("📖 API Docs: http://localhost:8000/docs")
    print("📁 Data file:", DATA_FILE)
    print("=" * 70)
    print("📊 Current Data:")
    print(f"   - Bidhaa: {len(data['products'])}")
    print(f"   - Mauzo: {len(data['sales'])}")
    print(f"   - Wafanyakazi: {len(data['employees'])}")
    print(f"   - Matawi: {len(data['branches'])}")
    print(f"   - Wasambazaji: {len(data['suppliers'])}")
    print(f"   - Wateja: {len(data['customers'])}")
    print("=" * 70)
    print("✅ Server inaanza... Press Ctrl+C to stop")
    print("=" * 70)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)