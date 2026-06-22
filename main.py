from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pyodbc
import uvicorn
import os
import tempfile
import shutil
import datetime

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# ──────────────────────────────────────────────────────────────
def get_db_connection():
    preferred = [
        "ODBC Driver 18 for SQL Server",
        "ODBC Driver 17 for SQL Server",
        "ODBC Driver 13 for SQL Server",
    ]
    available = pyodbc.drivers()
    driver = None
    for d in preferred:
        if d in available:
            driver = d
            break
    if not driver:
        for d in available:
            if 'SQL Server' in d:
                driver = d
                break
    if not driver:
        raise Exception("مفيش ODBC Driver - حمّل ODBC Driver 18 من Microsoft")
    conn_str = (
        f"Driver={{{driver}}};"
        "Server=.;"
        "Database=Ahl Elsona Coffee;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    try:
        return pyodbc.connect(conn_str, timeout=5)
    except Exception as e:
        raise Exception(f"فشل الاتصال بـ SQL Server: {e}")


def get_db_connection_autocommit():
    """connection بـ autocommit=True للـ BACKUP و RESTORE فقط"""
    preferred = ["ODBC Driver 18 for SQL Server","ODBC Driver 17 for SQL Server","ODBC Driver 13 for SQL Server"]
    available = pyodbc.drivers()
    driver = next((d for d in preferred if d in available), None)
    if not driver:
        driver = next((d for d in available if "SQL Server" in d), None)
    if not driver:
        raise Exception("مفيش ODBC Driver")
    conn_str = (f"Driver={{{driver}}};Server=.;Database=Ahl Elsona Coffee;Trusted_Connection=yes;TrustServerCertificate=yes;")
    return pyodbc.connect(conn_str, timeout=5, autocommit=True)

# ──────────────────────────────────────────────────────────────
def run_migrations():
    """تشغيل التعديلات على الداتابيز أوتوماتيك عند بدء السيستم"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # ── Category ──
        cursor.execute("SELECT COUNT(*) FROM sys.columns WHERE object_id = OBJECT_ID(N'[products_sc.Product]') AND name = 'Category'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("ALTER TABLE [products_sc.Product] ADD Category NVARCHAR(50) NOT NULL DEFAULT N'مشاريب'")
            conn.commit()
            # تعيين تصنيف البن أولاً للمنتجات التي تحتوي "بن" في الاسم فقط
            cursor.execute("""
                UPDATE [products_sc.Product] SET Category = N'بن'
                WHERE ProductName LIKE N'%بن%'
            """)
            conn.commit()
            cursor.execute("""
                UPDATE [products_sc.Product] SET Category = N'مشاريب'
                WHERE ProductName LIKE N'%مشروب%' OR ProductName LIKE N'%شاي%'
                   OR ProductName LIKE N'%كابتشينو%' OR ProductName LIKE N'%لاتيه%'
                   OR ProductName LIKE N'%نسكافيه%' OR ProductName LIKE N'%كافي ميكس%'
                   OR ProductName LIKE N'%سحلب%' OR ProductName LIKE N'%قرفه%'
                   OR ProductName LIKE N'%اعشاب%' OR ProductName LIKE N'%أعشاب%'
                   OR ProductName LIKE N'%عصير%' OR ProductName LIKE N'%طاقه%'
                   OR ProductName LIKE N'%Volt%' OR ProductName LIKE N'%مياه%'
                   OR ProductName LIKE N'%Cola%' OR ProductName LIKE N'%cola%'
                   OR ProductName LIKE N'%كولا%' OR ProductName LIKE N'%Twist%'
                   OR ProductName LIKE N'%twist%'
            """)
            conn.commit()
            cursor.execute("""
                UPDATE [products_sc.Product] SET Category = N'منتجات معلبة'
                WHERE ProductName LIKE N'%بسكويت%' OR ProductName LIKE N'%كيكه%'
                   OR ProductName LIKE N'%معمول%' OR ProductName LIKE N'%تمور%'
                   OR ProductName LIKE N'%تمره%' OR ProductName LIKE N'%تمر%'
                   OR ProductName LIKE N'%استرو%' OR ProductName LIKE N'%علبه%'
                   OR ProductName LIKE N'%Cake%' OR ProductName LIKE N'%كوفي بريك%'
            """)
            conn.commit()

        # ── Branches ──
        # ═══════════════════════════════════════════════════════
        # FIX: تصحيح المنتجات التي صنّفها الـ migration القديم بشكل خاطئ
        # (كان يعيّن "بن" لكل المنتجات ثم يصحح — لكن إذا فشل التصحيح تبقى "بن")
        # هذا الكود يعمل دائماً عند بدء التشغيل لضمان صحة التصنيف
        cursor.execute("""
            UPDATE [products_sc.Product] SET Category = N'مشاريب'
            WHERE Category = N'بن'
              AND (
                ProductName LIKE N'%مشروب%' OR ProductName LIKE N'%شاي%'
                OR ProductName LIKE N'%كابتشينو%' OR ProductName LIKE N'%لاتيه%'
                OR ProductName LIKE N'%نسكافيه%' OR ProductName LIKE N'%كافي ميكس%'
                OR ProductName LIKE N'%سحلب%' OR ProductName LIKE N'%قرفه%'
                OR ProductName LIKE N'%اعشاب%' OR ProductName LIKE N'%أعشاب%'
                OR ProductName LIKE N'%عصير%' OR ProductName LIKE N'%طاقه%'
                OR ProductName LIKE N'%Volt%' OR ProductName LIKE N'%مياه%'
                OR ProductName LIKE N'%Cola%' OR ProductName LIKE N'%cola%'
                OR ProductName LIKE N'%كولا%' OR ProductName LIKE N'%Twist%'
                OR ProductName LIKE N'%twist%'
              )
        """)
        conn.commit()
        cursor.execute("""
            UPDATE [products_sc.Product] SET Category = N'منتجات معلبة'
            WHERE Category = N'بن'
              AND (
                ProductName LIKE N'%بسكويت%' OR ProductName LIKE N'%كيكه%'
                OR ProductName LIKE N'%معمول%' OR ProductName LIKE N'%تمور%'
                OR ProductName LIKE N'%تمره%' OR ProductName LIKE N'%تمر%'
                OR ProductName LIKE N'%استرو%' OR ProductName LIKE N'%علبه%'
                OR ProductName LIKE N'%Cake%' OR ProductName LIKE N'%كوفي بريك%'
              )
        """)
        conn.commit()
        # ═══════════════════════════════════════════════════════
        cursor.execute("SELECT COUNT(*) FROM sysobjects WHERE name='Branches' AND xtype='U'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                CREATE TABLE Branches (
                    BranchID   INT PRIMARY KEY IDENTITY,
                    BranchName NVARCHAR(150) NOT NULL,
                    Location   NVARCHAR(250),
                    IsActive   BIT NOT NULL DEFAULT 1
                )
            """)
            conn.commit()

        # ── إضافة عمود IsActive للفروع لو مش موجود (migration) ──
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_NAME = 'Branches' AND COLUMN_NAME = 'IsActive'
            )
            ALTER TABLE Branches ADD IsActive BIT NOT NULL DEFAULT 1
        """)
        conn.commit()

        # ── ضمان وجود الفرع الرئيسي دايماً ──
        default_branches = [
            ("الفرع الرئيسي", "المقر الرئيسي"),
        ]
        for branch_name, location in default_branches:
            cursor.execute("SELECT COUNT(*) FROM Branches WHERE BranchName = ?", (branch_name,))
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    "INSERT INTO Branches (BranchName, Location) VALUES (?, ?)",
                    (branch_name, location)
                )
        conn.commit()

        # ── تفعيل الفرع الرئيسي ──
        for active_branch in ["الفرع الرئيسي"]:
            cursor.execute(
                "UPDATE Branches SET IsActive = 1 WHERE BranchName = ?",
                (active_branch,)
            )
        # إخفاء الفروع غير المستخدمة
        for hidden_branch in ["فرع الإسكندرية", "ملف العبد", "الجراج"]:
            cursor.execute("UPDATE Branches SET IsActive = 0 WHERE BranchName = ?", (hidden_branch,))
        conn.commit()

        # ── BranchStock ──
        cursor.execute("SELECT COUNT(*) FROM sysobjects WHERE name='BranchStock' AND xtype='U'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                CREATE TABLE BranchStock (
                    StockID   INT           PRIMARY KEY IDENTITY,
                    BranchID  INT           NOT NULL,
                    ProductID INT           NOT NULL,
                    Quantity  DECIMAL(12,2) NOT NULL DEFAULT 0,
                    CONSTRAINT UQ_BranchProduct UNIQUE (BranchID, ProductID),
                    CONSTRAINT FK_BS_Branch  FOREIGN KEY (BranchID)  REFERENCES Branches(BranchID),
                    CONSTRAINT FK_BS_Product FOREIGN KEY (ProductID) REFERENCES [products_sc.Product](ProductID)
                )
            """)
            conn.commit()

        # ── تأكد كل الفروع × كل المنتجات عندهم صف في BranchStock ──
        cursor.execute("""
            INSERT INTO BranchStock (BranchID, ProductID, Quantity)
            SELECT b.BranchID, p.ProductID, 0
            FROM Branches b
            CROSS JOIN [products_sc.Product] p
            WHERE NOT EXISTS (
                SELECT 1 FROM BranchStock bs
                WHERE bs.BranchID = b.BranchID AND bs.ProductID = p.ProductID
            )
        """)
        conn.commit()

        # ── Expenses ──
        cursor.execute("SELECT COUNT(*) FROM sysobjects WHERE name='Expenses' AND xtype='U'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                CREATE TABLE Expenses (
                    ExpenseID   INT           PRIMARY KEY IDENTITY,
                    Amount      DECIMAL(10,2) NOT NULL,
                    Description NVARCHAR(500) NOT NULL DEFAULT '',
                    ReceiptPath NVARCHAR(500) NOT NULL DEFAULT '',
                    ExpenseType NVARCHAR(20)  NOT NULL DEFAULT N'Drawer',
                    ShiftID     INT           NULL,
                    Branch      NVARCHAR(100) NOT NULL DEFAULT '',
                    CreatedAt   DATETIME      NOT NULL DEFAULT GETDATE(),
                    FOREIGN KEY (ShiftID) REFERENCES [users_sc.Shifts](ShiftID)
                )
            """)
            conn.commit()

        # ── Tawareed (التوريدات) ──
        cursor.execute("SELECT COUNT(*) FROM sysobjects WHERE name='Tawareed' AND xtype='U'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                CREATE TABLE Tawareed (
                    TawareedID  INT           PRIMARY KEY IDENTITY,
                    Amount      DECIMAL(10,2) NOT NULL,
                    WardaNumber INT           NOT NULL DEFAULT 1,
                    ShiftID     INT           NULL,
                    Branch      NVARCHAR(100) NOT NULL DEFAULT '',
                    CashierName NVARCHAR(150) NOT NULL DEFAULT '',
                    Notes       NVARCHAR(500) NOT NULL DEFAULT '',
                    CreatedAt   DATETIME      NOT NULL DEFAULT GETDATE()
                )
            """)
            conn.commit()

        # ── Settings (الإعدادات العامة) ──
        cursor.execute("SELECT COUNT(*) FROM sysobjects WHERE name='Settings' AND xtype='U'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                CREATE TABLE Settings (
                    SettingKey   NVARCHAR(100) PRIMARY KEY,
                    SettingValue NVARCHAR(500) NOT NULL DEFAULT ''
                )
            """)
            conn.commit()

        conn.close()
    except Exception as e:
        print(f"Migration warning: {e}")

try:
    run_migrations()
except:
    pass

# ══════════════════════════════════════════════════════════════
#  LOGIN  — يدعم user2 و "User 2" وكل الصيغ
# ══════════════════════════════════════════════════════════════
@app.post("/login")
def login(username: str, password: str):
    # تطبيع اسم المستخدم: نزّل الحروف وازل المسافات والشرطة السفلية
    raw = username.strip()
    normalized = raw.lower().replace(" ", "").replace("_", "")

    if normalized == "admin" and password == "123":
        return {"status": "success", "role": "admin", "name": "المدير", "branch": None}

    BRANCH_USERS = {
        "user1": {"password": "123", "branch": "الفرع الرئيسي",  "name": "كاشير الفرع الرئيسي"},
        "user2": {"password": "123", "branch": "ملف العبد",       "name": "كاشير ملف العبد"},
        "user3": {"password": "123", "branch": "الجراج",          "name": "كاشير الجراج"},
    }
    if normalized in BRANCH_USERS:
        u = BRANCH_USERS[normalized]
        if password == u["password"]:
            return {"status": "success", "role": "user", "name": u["name"], "branch": u["branch"]}

    return {"status": "error", "message": "بيانات خاطئة"}

# ══════════════════════════════════════════════════════════════
#  PRODUCTS — عرض عام (للأدمن)
# ══════════════════════════════════════════════════════════════
@app.get("/products")
def get_products():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sys.columns WHERE object_id = OBJECT_ID(N'[products_sc.Product]') AND name = 'Category'")
        has_category = cursor.fetchone()[0] > 0
        if has_category:
            cursor.execute("SELECT ProductID, ProductName, UnitPrice, Quantity_On_Hand, ISNULL(Category, N'مشاريب') FROM [products_sc.Product]")
        else:
            cursor.execute("SELECT ProductID, ProductName, UnitPrice, Quantity_On_Hand FROM [products_sc.Product]")
        rows = cursor.fetchall()

        def guess_category(name):
            if any(x in name for x in ['مشروب','شاي','كابتشينو','لاتيه','نسكافيه','كافي ميكس','سحلب','قرفه','اعشاب','أعشاب','عصير','طاقه','Volt','مياه','Cola','cola','Twist','twist','كولا']):
                return 'مشاريب'
            if any(x in name for x in ['بسكويت','كيكه','معمول','تمور','تمره','تمر','استرو','علبه','Cake','كوفي بريك']):
                return 'منتجات معلبة'
            # لا تفترض "بن" إلا لو الاسم يحتوي "بن" صراحةً
            if 'بن' in name:
                return 'بن'
            return 'مشاريب'

        data = []
        for r in rows:
            cat = r[4] if has_category else guess_category(r[1])
            data.append({"id": r[0], "name": r[1], "price": float(r[2]), "stock": float(r[3]), "category": cat})
        conn.close()
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  PRODUCTS — مخزن فرع معين
# ══════════════════════════════════════════════════════════════
@app.get("/branch-products")
def get_branch_products(branch: str):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT BranchID FROM Branches WHERE BranchName = ?", (branch,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail=f"الفرع '{branch}' غير موجود")
        branch_id = row[0]
        cursor.execute("""
            SELECT p.ProductID, p.ProductName, p.UnitPrice,
                   ISNULL(bs.Quantity, 0) AS BranchQty,
                   ISNULL(p.Category, N'مشاريب') AS Category
            FROM [products_sc.Product] p
            LEFT JOIN BranchStock bs
                   ON bs.ProductID = p.ProductID AND bs.BranchID = ?
            ORDER BY p.ProductName
        """, (branch_id,))
        rows = cursor.fetchall()
        conn.close()
        return [{"id": r[0], "name": r[1], "price": float(r[2]),
                 "stock": float(r[3]), "category": r[4]} for r in rows]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  STOCK — مخزن كل الفروع (للأدمن)
# ══════════════════════════════════════════════════════════════
@app.get("/all-branches-stock")
def get_all_branches_stock():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT BranchID, BranchName, Location FROM Branches WHERE IsActive = 1 ORDER BY BranchID")
        branches = cursor.fetchall()
        result = []
        for br in branches:
            branch_id, branch_name, location = br[0], br[1], br[2] or ""
            cursor.execute("""
                SELECT p.ProductID, p.ProductName, p.UnitPrice,
                       ISNULL(bs.Quantity, 0) AS Qty,
                       ISNULL(p.Category, N'مشاريب') AS Category
                FROM [products_sc.Product] p
                LEFT JOIN BranchStock bs
                       ON bs.ProductID = p.ProductID AND bs.BranchID = ?
                ORDER BY p.Category, p.ProductName
            """, (branch_id,))
            products = [{"id": r[0], "name": r[1], "price": float(r[2]),
                         "stock": float(r[3]), "category": r[4]}
                        for r in cursor.fetchall()]
            low_count = sum(1 for p in products
                           if (p["category"] == "بن") and p["stock"] <= 5000
                           or (p["category"] != "بن") and p["stock"] <= 20)
            result.append({
                "branch_id":   branch_id,
                "name":        branch_name,
                "location":    location,
                "products":    products,
                "low_count":   low_count,
                "total_items": len(products),
            })
        conn.close()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  ADD STOCK
# ══════════════════════════════════════════════════════════════
@app.post("/add-stock")
def add_stock(product_id: int, added_qty: float, branch: str = None):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        if not branch:
            raise HTTPException(status_code=400, detail="اسم الفرع مطلوب")
        cursor.execute("SELECT BranchID FROM Branches WHERE BranchName = ?", (branch,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail=f"الفرع '{branch}' غير موجود")
        branch_id = row[0]
        cursor.execute("""
            IF NOT EXISTS (SELECT 1 FROM BranchStock WHERE BranchID=? AND ProductID=?)
                INSERT INTO BranchStock (BranchID, ProductID, Quantity) VALUES (?, ?, 0)
        """, (branch_id, product_id, branch_id, product_id))
        conn.commit()
        cursor.execute("""
            UPDATE BranchStock
            SET Quantity = Quantity + ?
            WHERE BranchID = ? AND ProductID = ?
        """, (added_qty, branch_id, product_id))
        conn.commit()
        conn.close()
        return {"status": "success"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  PROCESS INVOICE
# ══════════════════════════════════════════════════════════════
@app.post("/process-invoice")
def process_invoice(product_id: int, qty: float, emp_id: int,
                    shift_id: int = None, method: str = "Cash", branch: str = None):
    conn = None
    try:
        conn = get_db_connection()
        conn.autocommit = False
        cursor = conn.cursor()
        cursor.execute("SELECT UnitPrice, ISNULL(Category, N'مشاريب') FROM [products_sc.Product] WHERE ProductID = ?", (product_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المنتج غير موجود")
        unit_price_raw = float(row[0])
        # IMPORTANT: use exact equality (==) not "in" to avoid false matches.
        # Also: never default unknown category to "بن" — default to "مشاريب" (sold by piece).
        category = (row[1] or "مشاريب").strip()

        # البن فقط: السعر بالكيلو والكمية بالجرام → نخزّن السعر بالجرام (÷1000)
        # كل الفئات الأخرى: السعر بالقطعة والكمية بالقطعة → نخزّن كما هو
        if category == "بن":
            unit_price = unit_price_raw / 1000.0   # EGP per gram
        else:
            unit_price = unit_price_raw             # EGP per piece
        if branch:
            cursor.execute("SELECT BranchID FROM Branches WHERE BranchName = ?", (branch,))
            br = cursor.fetchone()
            if not br:
                raise HTTPException(status_code=404, detail=f"الفرع '{branch}' غير موجود")
            branch_id = br[0]
            cursor.execute("""
                SELECT Quantity FROM BranchStock
                WHERE BranchID = ? AND ProductID = ?
            """, (branch_id, product_id))
            stock_row = cursor.fetchone()
            current_stock = float(stock_row[0]) if stock_row else 0.0
            if current_stock < qty:
                raise HTTPException(status_code=400,
                    detail=f"مخزون الفرع '{branch}' للصنف ده {current_stock} فقط")
            cursor.execute("""
                UPDATE BranchStock
                SET Quantity = Quantity - ?
                WHERE BranchID = ? AND ProductID = ?
            """, (qty, branch_id, product_id))
        else:
            cursor.execute("SELECT Quantity_On_Hand FROM [products_sc.Product] WHERE ProductID = ?", (product_id,))
            current_stock = float(cursor.fetchone()[0])
            if current_stock < qty:
                raise HTTPException(status_code=400, detail=f"الكمية المتاحة {current_stock} فقط")
            cursor.execute("UPDATE [products_sc.Product] SET Quantity_On_Hand = Quantity_On_Hand - ? WHERE ProductID = ?",
                           (qty, product_id))
        cursor.execute("""
            INSERT INTO [sales_sc.Sold]
                (Quantity, UnitPrice, EmployeeID, ProductID, ShiftID, PaymentMethod, SaleDate)
            VALUES (?, ?, ?, ?, ?, ?, GETDATE())
        """, (qty, unit_price, emp_id, product_id, shift_id, method))
        conn.commit()
        conn.close()
        return {"status": "success", "unit_price": unit_price}
    except HTTPException:
        if conn: conn.rollback(); conn.close()
        raise
    except Exception as e:
        if conn: conn.rollback(); conn.close()
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  PRODUCTS CRUD
# ══════════════════════════════════════════════════════════════
@app.post("/add-product")
def add_product(name: str, price: float, stock: int,
                supplier_id: int = 1, min_price: float = 0, category: str = "مشاريب"):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sys.columns WHERE object_id = OBJECT_ID(N'[products_sc.Product]') AND name = 'Category'")
        has_category = cursor.fetchone()[0] > 0
        if has_category:
            cursor.execute("INSERT INTO [products_sc.Product] (ProductName, UnitPrice, Quantity_On_Hand, SupplierID, min_price, Category) OUTPUT INSERTED.ProductID VALUES (?, ?, ?, ?, ?, ?)",
                           (name, price, stock, supplier_id, min_price, category))
        else:
            cursor.execute("INSERT INTO [products_sc.Product] (ProductName, UnitPrice, Quantity_On_Hand, SupplierID, min_price) OUTPUT INSERTED.ProductID VALUES (?, ?, ?, ?, ?)",
                           (name, price, stock, supplier_id, min_price))
        new_product_id = cursor.fetchone()[0]
        conn.commit()
        cursor.execute("SELECT BranchID FROM Branches")
        for br in cursor.fetchall():
            cursor.execute("""
                IF NOT EXISTS (SELECT 1 FROM BranchStock WHERE BranchID=? AND ProductID=?)
                    INSERT INTO BranchStock (BranchID, ProductID, Quantity) VALUES (?, ?, 0)
            """, (br[0], new_product_id, br[0], new_product_id))
        conn.commit()
        conn.close()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/update-product")
def update_product(product_id: int, name: str = None, price: float = None, category: str = None):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sys.columns WHERE object_id = OBJECT_ID(N'[products_sc.Product]') AND name = 'Category'")
        has_category = cursor.fetchone()[0] > 0
        updates = []; params = []
        if name:    updates.append("ProductName=?"); params.append(name)
        if price is not None: updates.append("UnitPrice=?"); params.append(price)
        if category and has_category: updates.append("Category=?"); params.append(category)
        if updates:
            params.append(product_id)
            cursor.execute(f"UPDATE [products_sc.Product] SET {', '.join(updates)} WHERE ProductID=?", params)
        conn.commit(); conn.close()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  SUPPLIERS
# ══════════════════════════════════════════════════════════════
@app.get("/suppliers")
def get_suppliers():
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT SupplierID, Name, Phone, Email, Address FROM [products_sc.suppliers]")
        rows = cursor.fetchall()
        data = [{"id": r[0], "name": r[1], "phone": r[2] or "", "email": r[3] or "", "address": r[4] or ""} for r in rows]
        conn.close(); return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/add-supplier")
def add_supplier(name: str, phone: str, email: str = "", address: str = ""):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("INSERT INTO [products_sc.suppliers] (Name, Phone, Email, Address) VALUES (?, ?, ?, ?)", (name, phone, email, address))
        conn.commit(); conn.close()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/delete-supplier")
def delete_supplier(supplier_id: int):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM [products_sc.Product] WHERE SupplierID = ?", (supplier_id,))
        count = cursor.fetchone()[0]
        if count > 0:
            conn.close()
            raise HTTPException(status_code=400, detail=f"لا يمكن الحذف - مرتبط بـ {count} منتج")
        cursor.execute("DELETE FROM [products_sc.suppliers] WHERE SupplierID = ?", (supplier_id,))
        conn.commit(); conn.close()
        return {"status": "success"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  SHIFTS
# ══════════════════════════════════════════════════════════════
@app.post("/open-shift")
def open_shift(branch: str, cashier: str):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("INSERT INTO [users_sc.Shifts] (Branch, CashierName, StartTime, IsClosed) OUTPUT INSERTED.ShiftID VALUES (?, ?, GETDATE(), 0)", (branch, cashier))
        shift_id = cursor.fetchone()[0]
        conn.commit(); conn.close()
        return {"shift_id": int(shift_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/close-shift")
def close_shift(shift_id: int):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("UPDATE [users_sc.Shifts] SET EndTime=GETDATE(), IsClosed=1 WHERE ShiftID=?", (shift_id,))
        conn.commit(); conn.close()
        return {"status": "closed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  EXPENSES — المصاريف
# ══════════════════════════════════════════════════════════════
@app.post("/add-expense")
def add_expense(amount: float, description: str = "", receipt_path: str = "",
                expense_type: str = "Drawer", shift_id: int = None, branch: str = ""):
    try:
        if amount <= 0:
            raise HTTPException(status_code=400, detail="المبلغ يجب أن يكون أكبر من صفر")
        if expense_type not in ("Drawer", "External"):
            raise HTTPException(status_code=400, detail="نوع المصروف غير صحيح")
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Expenses (Amount, Description, ReceiptPath, ExpenseType, ShiftID, Branch, CreatedAt)
            VALUES (?, ?, ?, ?, ?, ?, GETDATE())
        """, (amount, description, receipt_path, expense_type, shift_id, branch))
        conn.commit(); conn.close()
        return {"status": "success"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/expenses-today")
def get_expenses_today(branch: str = None):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        if branch:
            cursor.execute("""
                SELECT ExpenseID, Amount, Description, ReceiptPath, ExpenseType, Branch, CreatedAt
                FROM Expenses
                WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
                  AND Branch = ?
                ORDER BY CreatedAt DESC
            """, (branch,))
        else:
            cursor.execute("""
                SELECT ExpenseID, Amount, Description, ReceiptPath, ExpenseType, Branch, CreatedAt
                FROM Expenses
                WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
                ORDER BY CreatedAt DESC
            """)
        rows = cursor.fetchall()
        data = [{
            "id":           r[0],
            "amount":       float(r[1]),
            "description":  r[2] or "",
            "receipt_path": r[3] or "",
            "type":         r[4],
            "branch":       r[5] or "",
            "time":         r[6].strftime("%I:%M %p") if r[6] else ""
        } for r in rows]
        conn.close()
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/expenses-by-shift")
def get_expenses_by_shift(shift_id: int):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("""
            SELECT ExpenseID, Amount, Description, ReceiptPath, ExpenseType, Branch, CreatedAt
            FROM Expenses WHERE ShiftID = ? ORDER BY CreatedAt DESC
        """, (shift_id,))
        rows = cursor.fetchall()
        data = [{
            "id":           r[0],
            "amount":       float(r[1]),
            "description":  r[2] or "",
            "receipt_path": r[3] or "",
            "type":         r[4],
            "branch":       r[5] or "",
            "time":         r[6].strftime("%I:%M %p") if r[6] else ""
        } for r in rows]
        conn.close()
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  HELPER — وقت آخر توريد اليوم للفرع
# ══════════════════════════════════════════════════════════════
def get_last_tawareed_time(cursor, branch: str = None):
    """يرجع وقت آخر توريد تم اليوم للفرع المحدد.
    لو مفيش توريد اليوم يرجع None (يعني ما فيش فلتر)."""
    if branch:
        cursor.execute("""
            SELECT MAX(CreatedAt) FROM Tawareed
            WHERE Branch = ?
              AND CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
        """, (branch,))
    else:
        cursor.execute("""
            SELECT MAX(CreatedAt) FROM Tawareed
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
        """)
    row = cursor.fetchone()
    return row[0] if row and row[0] else None


# ══════════════════════════════════════════════════════════════
#  DAY REPORT — تقرير اليوم الشامل (مبيعات + مصاريف)
# ══════════════════════════════════════════════════════════════
@app.get("/day-report")
def get_day_report(branch: str = None):
    try:
        conn = get_db_connection(); cursor = conn.cursor()

        # ── فلتر التوريد: لو في توريد اليوم اعرض بس اللي بعده ──
        last_twd = get_last_tawareed_time(cursor, branch)
        if last_twd:
            twd_filter_sales   = " AND s.SaleDate > ?"
            twd_filter_expense = " AND CreatedAt > ?"
            twd_param          = (last_twd,)
        else:
            twd_filter_sales   = ""
            twd_filter_expense = ""
            twd_param          = ()

        branch_filter = " AND sh.Branch = ?" if branch else ""
        params_b = (branch,) if branch else ()

        # إجمالي المبيعات وعدد الفواتير
        cursor.execute(f"""
            SELECT
                ISNULL(SUM(s.Quantity * s.UnitPrice), 0) AS TotalSales,
                COUNT(DISTINCT s.SoldID) AS InvoiceCount
            FROM [sales_sc.Sold] s
            LEFT JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
            {branch_filter}
            {twd_filter_sales}
        """, params_b + twd_param)
        r = cursor.fetchone()
        total_sales   = round(float(r[0]), 2)
        invoice_count = int(r[1])

        # ملخص طرق الدفع
        cursor.execute(f"""
            SELECT s.PaymentMethod, SUM(s.Quantity * s.UnitPrice) AS Total
            FROM [sales_sc.Sold] s
            LEFT JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
            {branch_filter}
            {twd_filter_sales}
            GROUP BY s.PaymentMethod
            ORDER BY Total DESC
        """, params_b + twd_param)
        payment_summary = [{"method": row[0] or "كاش", "total": round(float(row[1]), 2)} for row in cursor.fetchall()]

        # مصاريف الدرج اليوم (بعد آخر توريد فقط)
        expense_branch_filter = " AND Branch = ?" if branch else ""
        cursor.execute(f"""
            SELECT ISNULL(SUM(Amount), 0)
            FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
              AND ExpenseType = 'Drawer'
            {expense_branch_filter}
            {twd_filter_expense}
        """, params_b + twd_param)
        drawer_expenses = round(float(cursor.fetchone()[0]), 2)

        # قائمة مصاريف الدرج
        cursor.execute(f"""
            SELECT Amount, Description, CreatedAt
            FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
              AND ExpenseType = 'Drawer'
            {expense_branch_filter}
            {twd_filter_expense}
            ORDER BY CreatedAt DESC
        """, params_b + twd_param)
        drawer_list = [{"amount": float(r[0]), "description": r[1] or "", "time": r[2].strftime("%I:%M %p") if r[2] else ""} for r in cursor.fetchall()]

        # مصاريف خارجية
        cursor.execute(f"""
            SELECT ISNULL(SUM(Amount), 0)
            FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
              AND ExpenseType = 'External'
            {expense_branch_filter}
            {twd_filter_expense}
        """, params_b + twd_param)
        external_expenses = round(float(cursor.fetchone()[0]), 2)

        # قائمة المصاريف الخارجية
        cursor.execute(f"""
            SELECT Amount, Description, CreatedAt
            FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE)
              AND ExpenseType = 'External'
            {expense_branch_filter}
            {twd_filter_expense}
            ORDER BY CreatedAt DESC
        """, params_b + twd_param)
        external_list = [{"amount": float(r[0]), "description": r[1] or "", "time": r[2].strftime("%I:%M %p") if r[2] else ""} for r in cursor.fetchall()]

        # صافي اليوم = مبيعات - مصاريف الدرج فقط
        net_day = round(total_sales - drawer_expenses, 2)

        conn.close()
        return {
            "total_sales":       total_sales,
            "invoice_count":     invoice_count,
            "drawer_expenses":   drawer_expenses,
            "drawer_list":       drawer_list,
            "external_expenses": external_expenses,
            "external_list":     external_list,
            "payment_summary":   payment_summary,
            "net_day":           net_day,
            "reset_after_tawareed": last_twd is not None,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  SALES
# ══════════════════════════════════════════════════════════════
@app.get("/sales-today")
def get_sales_today(branch: str = None):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        last_twd = get_last_tawareed_time(cursor, branch)
        twd_filter = " AND s.SaleDate > ?" if last_twd else ""
        twd_param  = (last_twd,) if last_twd else ()
        if branch:
            cursor.execute(f"""
                SELECT s.SoldID, p.ProductName, s.Quantity, s.UnitPrice,
                       (s.Quantity * s.UnitPrice) as TotalPrice,
                       s.SaleDate, s.PaymentMethod
                FROM [sales_sc.Sold] s
                JOIN [products_sc.Product] p ON s.ProductID = p.ProductID
                LEFT JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
                  AND (sh.Branch = ? OR sh.Branch IS NULL)
                {twd_filter}
                ORDER BY s.SaleDate DESC
            """, (branch,) + twd_param)
        else:
            cursor.execute(f"""
                SELECT s.SoldID, p.ProductName, s.Quantity, s.UnitPrice,
                       (s.Quantity * s.UnitPrice) as TotalPrice,
                       s.SaleDate, s.PaymentMethod
                FROM [sales_sc.Sold] s
                JOIN [products_sc.Product] p ON s.ProductID = p.ProductID
                WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
                {twd_filter}
                ORDER BY s.SaleDate DESC
            """, twd_param)
        rows = cursor.fetchall()
        data = [{"sold_id": r[0], "product_name": r[1], "qty": float(r[2]), "unit_price": float(r[3]),
                 "total_price": float(r[4]),
                 "time": r[5].strftime("%I:%M %p") if r[5] else "",
                 "payment": r[6] or "كاش"} for r in rows]
        conn.close(); return data
    except Exception as e:
        return {"error": str(e)}


# ══════════════════════════════════════════════════════════════
#  DELETE INVOICE  (admin only — password 123)
# ══════════════════════════════════════════════════════════════
@app.delete("/invoice/{sold_id}")
def delete_invoice(sold_id: int, admin_password: str):
    if admin_password != "123":
        raise HTTPException(status_code=401, detail="كلمة مرور الأدمن غلط")
    conn = None
    try:
        conn = get_db_connection()
        conn.autocommit = False
        cursor = conn.cursor()

        cursor.execute(
            "SELECT s.ProductID, s.Quantity, s.ShiftID "
            "FROM [sales_sc.Sold] s WHERE s.SoldID = ?",
            (sold_id,)
        )
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="العملية غير موجودة")
        product_id, qty, shift_id = row

        branch_id = None
        if shift_id:
            cursor.execute("SELECT Branch FROM [users_sc.Shifts] WHERE ShiftID = ?", (shift_id,))
            sh = cursor.fetchone()
            if sh and sh[0]:
                cursor.execute("SELECT BranchID FROM Branches WHERE BranchName = ?", (sh[0],))
                br = cursor.fetchone()
                if br:
                    branch_id = br[0]

        if branch_id:
            cursor.execute(
                "UPDATE BranchStock SET Quantity = Quantity + ? WHERE BranchID = ? AND ProductID = ?",
                (qty, branch_id, product_id)
            )
        else:
            cursor.execute(
                "UPDATE [products_sc.Product] SET Quantity_On_Hand = Quantity_On_Hand + ? WHERE ProductID = ?",
                (qty, product_id)
            )

        cursor.execute("DELETE FROM [sales_sc.Sold] WHERE SoldID = ?", (sold_id,))
        conn.commit()
        conn.close()
        return {"status": "deleted", "sold_id": sold_id}
    except HTTPException:
        if conn: conn.rollback(); conn.close()
        raise
    except Exception as e:
        if conn: conn.rollback(); conn.close()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard-stats")
def get_stats(branch: str = None):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        last_twd  = get_last_tawareed_time(cursor, branch)
        twd_filter = " AND s.SaleDate > ?" if last_twd else ""
        twd_param  = (last_twd,) if last_twd else ()
        if branch:
            cursor.execute(f"""
                SELECT ISNULL(SUM(s.Quantity * s.UnitPrice), 0)
                FROM [sales_sc.Sold] s
                JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
                  AND sh.Branch = ?
                {twd_filter}
            """, (branch,) + twd_param)
            sales = float(cursor.fetchone()[0] or 0)
            cursor.execute(f"""
                SELECT COUNT(s.SoldID)
                FROM [sales_sc.Sold] s
                JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
                  AND sh.Branch = ?
                {twd_filter}
            """, (branch,) + twd_param)
            orders = cursor.fetchone()[0] or 0
            cursor.execute("SELECT BranchID FROM Branches WHERE BranchName = ?", (branch,))
            br_row = cursor.fetchone()
            if br_row:
                branch_id = br_row[0]
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM BranchStock bs
                    JOIN [products_sc.Product] p ON bs.ProductID = p.ProductID
                    WHERE bs.BranchID = ?
                      AND (
                            (ISNULL(p.Category,N'مشاريب') = N'بن' AND bs.Quantity <= 5000)
                         OR (ISNULL(p.Category,N'مشاريب') <> N'بن' AND bs.Quantity <= 20)
                      )
                """, (branch_id,))
                low_stock = cursor.fetchone()[0] or 0
            else:
                low_stock = 0
        else:
            cursor.execute(f"""
                SELECT ISNULL(SUM(Quantity * UnitPrice), 0)
                FROM [sales_sc.Sold]
                WHERE CAST(SaleDate AS DATE) = CAST(GETDATE() AS DATE)
                {' AND SaleDate > ?' if last_twd else ''}
            """, twd_param)
            sales = float(cursor.fetchone()[0] or 0)
            cursor.execute(f"""
                SELECT COUNT(*) FROM [sales_sc.Sold]
                WHERE CAST(SaleDate AS DATE) = CAST(GETDATE() AS DATE)
                {' AND SaleDate > ?' if last_twd else ''}
            """, twd_param)
            orders = cursor.fetchone()[0] or 0
            cursor.execute("SELECT COUNT(*) FROM [products_sc.Product] WHERE (ISNULL(Category,N'مشاريب')=N'بن' AND Quantity_On_Hand<=5000) OR (ISNULL(Category,N'مشاريب')<>N'بن' AND Quantity_On_Hand<=20)")
            low_stock = cursor.fetchone()[0] or 0
        conn.close()
        return {"today_sales": round(sales, 2), "orders": orders, "low_stock": low_stock}
    except Exception as e:
        return {"today_sales": 0, "orders": 0, "low_stock": 0, "error": str(e)}

@app.get("/reports/sales-summary")
def get_sales_summary():
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("""
            SELECT TOP 10 p.ProductName, SUM(s.Quantity) as TotalQty,
                   SUM(s.Quantity * s.UnitPrice) as Revenue
            FROM [sales_sc.Sold] s JOIN [products_sc.Product] p ON s.ProductID = p.ProductID
            GROUP BY p.ProductName ORDER BY Revenue DESC
        """)
        top_products = [{"name": r[0], "qty": float(r[1]), "revenue": round(float(r[2]), 2)} for r in cursor.fetchall()]
        cursor.execute("""
            SELECT ISNULL(sh.CashierName, s.PaymentMethod),
                   SUM(s.Quantity * s.UnitPrice)
            FROM [sales_sc.Sold] s LEFT JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            GROUP BY ISNULL(sh.CashierName, s.PaymentMethod) ORDER BY 2 DESC
        """)
        staff = [{"name": r[0], "total": round(float(r[1]), 2)} for r in cursor.fetchall()]
        conn.close()
        return {"top_products": top_products, "staff_performance": staff}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sales-by-date")
def get_sales_by_date(date: str):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("""
            SELECT p.ProductName, s.Quantity, s.UnitPrice,
                   (s.Quantity * s.UnitPrice) as TotalPrice,
                   s.SaleDate, s.PaymentMethod,
                   ISNULL(sh.CashierName, 'غير محدد') as CashierName,
                   ISNULL(sh.ShiftID, 0) as ShiftID
            FROM [sales_sc.Sold] s
            JOIN [products_sc.Product] p ON s.ProductID = p.ProductID
            LEFT JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            WHERE CAST(s.SaleDate AS DATE) = ?
            ORDER BY s.SaleDate DESC
        """, (date,))
        rows = cursor.fetchall()
        data = [{"product_name": r[0], "qty": float(r[1]), "unit_price": float(r[2]),
                 "total_price": float(r[3]),
                 "time": r[4].strftime("%I:%M %p") if r[4] else "",
                 "payment": r[5] or "كاش", "cashier": r[6], "shift_id": r[7]} for r in rows]
        conn.close(); return data
    except Exception as e:
        return {"error": str(e)}

@app.get("/shifts-by-date")
def get_shifts_by_date(date: str):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("""
            SELECT sh.ShiftID, sh.CashierName, sh.Branch,
                   sh.StartTime, sh.EndTime, sh.IsClosed,
                   ISNULL(SUM(s.Quantity * s.UnitPrice), 0) as TotalSales,
                   COUNT(s.SoldID) as SalesCount
            FROM [users_sc.Shifts] sh
            LEFT JOIN [sales_sc.Sold] s ON sh.ShiftID = s.ShiftID
            WHERE CAST(sh.StartTime AS DATE) = ?
            GROUP BY sh.ShiftID, sh.CashierName, sh.Branch, sh.StartTime, sh.EndTime, sh.IsClosed
            ORDER BY sh.StartTime DESC
        """, (date,))
        rows = cursor.fetchall()
        data = [{"shift_id": r[0], "cashier": r[1], "branch": r[2],
                 "start_time": r[3].strftime("%I:%M %p") if r[3] else "",
                 "end_time": r[4].strftime("%I:%M %p") if r[4] else "مفتوحة",
                 "is_closed": bool(r[5]),
                 "total_sales": round(float(r[6]), 2), "sales_count": r[7]} for r in rows]
        conn.close(); return data
    except Exception as e:
        return {"error": str(e)}

@app.get("/shift-report")
def get_shift_report(shift_id: int):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("""
            SELECT ShiftID, CashierName, Branch, StartTime, EndTime, IsClosed
            FROM [users_sc.Shifts] WHERE ShiftID = ?
        """, (shift_id,))
        sh = cursor.fetchone()
        if not sh:
            raise HTTPException(status_code=404, detail="الوردية غير موجودة")
        cursor.execute("""
            SELECT p.ProductName, s.Quantity, s.UnitPrice,
                   (s.Quantity * s.UnitPrice) as TotalPrice,
                   s.SaleDate, s.PaymentMethod
            FROM [sales_sc.Sold] s
            JOIN [products_sc.Product] p ON s.ProductID = p.ProductID
            WHERE s.ShiftID = ? ORDER BY s.SaleDate
        """, (shift_id,))
        sales_rows = cursor.fetchall()
        cursor.execute("""
            SELECT ISNULL(SUM(s.Quantity * s.UnitPrice), 0),
                   ISNULL(SUM(CASE WHEN s.PaymentMethod IN ('كاش','Cash') THEN s.Quantity * s.UnitPrice ELSE 0 END), 0),
                   ISNULL(SUM(CASE WHEN s.PaymentMethod NOT IN ('كاش','Cash') THEN s.Quantity * s.UnitPrice ELSE 0 END), 0),
                   COUNT(s.SoldID)
            FROM [sales_sc.Sold] s WHERE s.ShiftID = ?
        """, (shift_id,))
        totals = cursor.fetchone()
        conn.close()
        return {
            "shift": {"shift_id": sh[0], "cashier": sh[1], "branch": sh[2],
                      "start_time": sh[3].strftime("%Y/%m/%d %I:%M %p") if sh[3] else "",
                      "end_time": sh[4].strftime("%Y/%m/%d %I:%M %p") if sh[4] else "مفتوحة",
                      "is_closed": bool(sh[5])},
            "totals": {"total": round(float(totals[0]), 2), "cash": round(float(totals[1]), 2),
                       "other": round(float(totals[2]), 2), "count": totals[3]},
            "sales": [{"product_name": r[0], "qty": float(r[1]), "unit_price": float(r[2]),
                       "total_price": float(r[3]),
                       "time": r[4].strftime("%I:%M %p") if r[4] else "",
                       "payment": r[5] or "كاش"} for r in sales_rows]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear-daily-sales")
def clear_daily_sales():
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("DELETE FROM [sales_sc.Sold] WHERE CAST(SaleDate AS DATE) = CAST(GETDATE() AS DATE)")
        conn.commit(); conn.close()
        return {"status": "cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  BRANCHES
# ══════════════════════════════════════════════════════════════
@app.get("/branches")
def get_branches():
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT BranchID, BranchName, Location FROM Branches WHERE IsActive = 1 ORDER BY BranchID")
        rows = cursor.fetchall(); conn.close()
        return [{"id": r[0], "name": r[1], "location": r[2] or ""} for r in rows]
    except:
        return [{"id": 1, "name": "الفرع الرئيسي", "location": "المقر الرئيسي"}]

@app.post("/add-branch")
def add_branch(name: str, location: str = ""):
    try:
        if not name or not name.strip():
            raise HTTPException(status_code=400, detail="اسم الفرع مطلوب")
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sysobjects WHERE name='Branches' AND xtype='U'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                CREATE TABLE Branches (
                    BranchID   INT PRIMARY KEY IDENTITY,
                    BranchName NVARCHAR(150) NOT NULL,
                    Location   NVARCHAR(250),
                    IsActive   BIT NOT NULL DEFAULT 1
                )
            """)
            conn.commit()
        cursor.execute("INSERT INTO Branches (BranchName, Location) OUTPUT INSERTED.BranchID VALUES (?, ?)",
                       (name.strip(), location.strip()))
        new_branch_id = cursor.fetchone()[0]
        conn.commit()
        cursor.execute("SELECT ProductID FROM [products_sc.Product]")
        for pr in cursor.fetchall():
            cursor.execute("""
                IF NOT EXISTS (SELECT 1 FROM BranchStock WHERE BranchID=? AND ProductID=?)
                    INSERT INTO BranchStock (BranchID, ProductID, Quantity) VALUES (?, ?, 0)
            """, (new_branch_id, pr[0], new_branch_id, pr[0]))
        conn.commit(); conn.close()
        return {"status": "success"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/delete-branch")
def delete_branch(branch_id: int):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT BranchName FROM Branches WHERE BranchID = ?", (branch_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="الفرع غير موجود")
        branch_name = row[0]
        cursor.execute("SELECT COUNT(*) FROM [users_sc.Shifts] WHERE Branch = ?", (branch_name,))
        cnt = cursor.fetchone()[0]
        if cnt > 0:
            conn.close()
            raise HTTPException(status_code=400, detail=f"لا يمكن الحذف - مرتبط بـ {cnt} وردية")
        cursor.execute("DELETE FROM BranchStock WHERE BranchID = ?", (branch_id,))
        cursor.execute("DELETE FROM Branches WHERE BranchID = ?", (branch_id,))
        conn.commit(); conn.close()
        return {"status": "deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cashiers")
def get_cashiers():
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT CashierName FROM [users_sc.Shifts]")
        rows = cursor.fetchall(); conn.close()
        return [{"name": r[0]} for r in rows]
    except:
        return []

# ══════════════════════════════════════════════════════════════
#  BRANCHES OVERVIEW
# ══════════════════════════════════════════════════════════════
@app.get("/branches-overview")
def get_branches_overview():
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT BranchID, BranchName, Location FROM Branches WHERE IsActive = 1 ORDER BY BranchID")
        branches_rows = cursor.fetchall()
        result = []
        for br in branches_rows:
            branch_id, branch_name, location = br[0], br[1], br[2] or ""
            cursor.execute("""
                SELECT ISNULL(SUM(s.Quantity * s.UnitPrice), 0)
                FROM [sales_sc.Sold] s JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE sh.Branch = ? AND CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
            """, (branch_name,))
            today_revenue = round(float(cursor.fetchone()[0]), 2)
            cursor.execute("""
                SELECT ISNULL(SUM(s.Quantity * s.UnitPrice), 0)
                FROM [sales_sc.Sold] s JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE sh.Branch = ? AND MONTH(s.SaleDate)=MONTH(GETDATE()) AND YEAR(s.SaleDate)=YEAR(GETDATE())
            """, (branch_name,))
            month_revenue = round(float(cursor.fetchone()[0]), 2)
            cursor.execute("""
                SELECT ISNULL(SUM(s.Quantity * s.UnitPrice), 0)
                FROM [sales_sc.Sold] s JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE sh.Branch = ?
            """, (branch_name,))
            total_revenue = round(float(cursor.fetchone()[0]), 2)
            cursor.execute("""
                SELECT COUNT(s.SoldID) FROM [sales_sc.Sold] s
                JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE sh.Branch = ? AND CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
            """, (branch_name,))
            today_orders = int(cursor.fetchone()[0])
            cursor.execute("SELECT COUNT(*) FROM [users_sc.Shifts] WHERE Branch = ? AND IsClosed = 0", (branch_name,))
            open_shifts = int(cursor.fetchone()[0])
            cursor.execute("SELECT COUNT(*) FROM [users_sc.Shifts] WHERE Branch = ? AND CAST(StartTime AS DATE) = CAST(GETDATE() AS DATE)", (branch_name,))
            today_shifts = int(cursor.fetchone()[0])
            cursor.execute("""
                SELECT COUNT(*) FROM BranchStock bs
                JOIN [products_sc.Product] p ON bs.ProductID = p.ProductID
                WHERE bs.BranchID = ?
                  AND ((ISNULL(p.Category,N'مشاريب') = N'بن' AND bs.Quantity <= 5000)
                    OR (ISNULL(p.Category,N'مشاريب') <> N'بن' AND bs.Quantity <= 20))
            """, (branch_id,))
            low_stock = int(cursor.fetchone()[0])
            cursor.execute("""
                SELECT TOP 5 p.ProductName, SUM(s.Quantity) as TotalQty,
                       SUM(s.Quantity * s.UnitPrice) as Revenue
                FROM [sales_sc.Sold] s
                JOIN [products_sc.Product] p ON s.ProductID = p.ProductID
                JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE sh.Branch = ?
                GROUP BY p.ProductName ORDER BY Revenue DESC
            """, (branch_name,))
            top_products = [{"name": r[0], "qty": float(r[1]), "revenue": round(float(r[2]), 2)} for r in cursor.fetchall()]
            cursor.execute("""
                SELECT CAST(s.SaleDate AS DATE) as Day, SUM(s.Quantity * s.UnitPrice) as DayRevenue
                FROM [sales_sc.Sold] s JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
                WHERE sh.Branch = ? AND s.SaleDate >= DATEADD(DAY, -6, CAST(GETDATE() AS DATE))
                GROUP BY CAST(s.SaleDate AS DATE) ORDER BY Day
            """, (branch_name,))
            weekly = [{"day": str(r[0]), "revenue": round(float(r[1]), 2)} for r in cursor.fetchall()]
            cursor.execute("SELECT DISTINCT CashierName FROM [users_sc.Shifts] WHERE Branch = ? AND CashierName IS NOT NULL ORDER BY CashierName", (branch_name,))
            cashiers = [r[0] for r in cursor.fetchall()]
            result.append({
                "branch_id": branch_id, "name": branch_name, "location": location,
                "today_revenue": today_revenue, "month_revenue": month_revenue,
                "total_revenue": total_revenue, "today_orders": today_orders,
                "open_shifts": open_shifts, "today_shifts": today_shifts,
                "low_stock": low_stock,
                "top_products": top_products, "weekly": weekly, "cashiers": cashiers,
            })
        conn.close()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/branch-detail")
def get_branch_detail(branch_name: str, date_from: str = None, date_to: str = None):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        if not date_from:
            cursor.execute("SELECT CONVERT(VARCHAR, DATEADD(DAY,-29,GETDATE()), 23)")
            date_from = cursor.fetchone()[0]
        if not date_to:
            cursor.execute("SELECT CONVERT(VARCHAR, GETDATE(), 23)")
            date_to = cursor.fetchone()[0]
        cursor.execute("""
            SELECT sh.ShiftID, sh.CashierName, sh.StartTime, sh.EndTime, sh.IsClosed,
                   ISNULL(SUM(s.Quantity * s.UnitPrice), 0) as Total,
                   COUNT(s.SoldID) as SalesCount
            FROM [users_sc.Shifts] sh LEFT JOIN [sales_sc.Sold] s ON sh.ShiftID = s.ShiftID
            WHERE sh.Branch = ? AND CAST(sh.StartTime AS DATE) BETWEEN ? AND ?
            GROUP BY sh.ShiftID, sh.CashierName, sh.StartTime, sh.EndTime, sh.IsClosed
            ORDER BY sh.StartTime DESC
        """, (branch_name, date_from, date_to))
        shifts = [{"shift_id": r[0], "cashier": r[1],
                   "start": r[2].strftime("%Y/%m/%d %I:%M %p") if r[2] else "",
                   "end": r[3].strftime("%Y/%m/%d %I:%M %p") if r[3] else "مفتوحة",
                   "is_closed": bool(r[4]), "total": round(float(r[5]), 2),
                   "sales_count": r[6]} for r in cursor.fetchall()]
        cursor.execute("""
            SELECT CAST(s.SaleDate AS DATE) as Day, SUM(s.Quantity * s.UnitPrice) as Rev, COUNT(s.SoldID) as Cnt
            FROM [sales_sc.Sold] s JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            WHERE sh.Branch = ? AND CAST(s.SaleDate AS DATE) BETWEEN ? AND ?
            GROUP BY CAST(s.SaleDate AS DATE) ORDER BY Day
        """, (branch_name, date_from, date_to))
        daily = [{"day": str(r[0]), "revenue": round(float(r[1]), 2), "orders": r[2]} for r in cursor.fetchall()]
        cursor.execute("""
            SELECT s.PaymentMethod, SUM(s.Quantity * s.UnitPrice) as Total
            FROM [sales_sc.Sold] s JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            WHERE sh.Branch = ? AND CAST(s.SaleDate AS DATE) BETWEEN ? AND ?
            GROUP BY s.PaymentMethod ORDER BY Total DESC
        """, (branch_name, date_from, date_to))
        payments = [{"method": r[0] or "كاش", "total": round(float(r[1]), 2)} for r in cursor.fetchall()]
        conn.close()
        return {"branch_name": branch_name, "date_from": date_from, "date_to": date_to,
                "shifts": shifts, "daily": daily, "payments": payments}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════
#  TAWAREED — التوريدات
# ══════════════════════════════════════════════════════════════

@app.post("/tawareed")
def create_tawareed(amount: float, branch: str, cashier_name: str,
                    shift_id: int = None, notes: str = ""):
    """تسجيل توريد جديد - يغلق الوردية الحالية ويحسب رقم الوردية التالية"""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # ── احسب رقم الوردية التالية (1 → 100 ثم يرجع من 1) ──
        cursor.execute(
            "SELECT ISNULL(MAX(WardaNumber), 0) FROM Tawareed WHERE Branch = ?",
            (branch,)
        )
        last_number = int(cursor.fetchone()[0])
        next_number = (last_number % 100) + 1

        # ── أغلق الوردية الحالية لو مفتوحة ──
        if shift_id:
            cursor.execute("""
                UPDATE [users_sc.Shifts]
                SET EndTime = GETDATE(), IsClosed = 1
                WHERE ShiftID = ? AND IsClosed = 0
            """, (shift_id,))
            conn.commit()

        # ── سجّل التوريد ──
        cursor.execute("""
            INSERT INTO Tawareed (Amount, WardaNumber, ShiftID, Branch, CashierName, Notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (amount, next_number, shift_id, branch, cashier_name, notes))
        conn.commit()

        cursor.execute("SELECT @@IDENTITY")
        new_id = int(cursor.fetchone()[0])
        conn.close()

        return {
            "status": "success",
            "tawareed_id": new_id,
            "warda_number": next_number
        }
    except Exception as e:
        if conn:
            try: conn.rollback(); conn.close()
            except: pass
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tawareed")
def get_tawareed(branch: str = None, limit: int = 200):
    """جلب أرشيف التوريدات"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        if branch:
            cursor.execute("""
                SELECT TawareedID, Amount, WardaNumber, ShiftID,
                       Branch, CashierName, Notes, CreatedAt
                FROM Tawareed
                WHERE Branch = ?
                ORDER BY CreatedAt DESC
                OFFSET 0 ROWS FETCH NEXT ? ROWS ONLY
            """, (branch, limit))
        else:
            cursor.execute("""
                SELECT TawareedID, Amount, WardaNumber, ShiftID,
                       Branch, CashierName, Notes, CreatedAt
                FROM Tawareed
                ORDER BY CreatedAt DESC
                OFFSET 0 ROWS FETCH NEXT ? ROWS ONLY
            """, (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [{
            "id":           r[0],
            "amount":       float(r[1]),
            "warda_number": r[2],
            "shift_id":     r[3],
            "branch":       r[4],
            "cashier":      r[5],
            "notes":        r[6],
            "created_at":   r[7].strftime("%Y/%m/%d %I:%M %p") if r[7] else ""
        } for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tawareed/next-number")
def get_next_warda_number(branch: str):
    """اعرف رقم الوردية القادمة"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT ISNULL(MAX(WardaNumber), 0) FROM Tawareed WHERE Branch = ?",
            (branch,)
        )
        last = int(cursor.fetchone()[0])
        conn.close()
        return {"next_number": (last % 100) + 1}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ══════════════════════════════════════════════════════════════
#  BACKUP & RESTORE  (JSON-based — شغال بدون صلاحيات SA)
# ══════════════════════════════════════════════════════════════

BACKUP_TABLES = [
    "[products_sc.suppliers]",
    "[products_sc.Product]",
    "[users_sc.Shifts]",
    "[sales_sc.Sold]",
    "Branches",
    "BranchStock",
    "Expenses",
    "Tawareed",
]

@app.get("/backup")
def backup_database():
    """تصدير كل البيانات كـ JSON — بيفتح Save dialog على Windows"""
    import json as _json
    import threading
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        backup_data = {"version": 1, "tables": {}}

        for table in BACKUP_TABLES:
            try:
                cursor.execute(f"SELECT * FROM {table}")
                cols = [col[0] for col in cursor.description]
                rows = []
                for row in cursor.fetchall():
                    record = {}
                    for col, val in zip(cols, row):
                        if hasattr(val, 'isoformat'):
                            val = val.isoformat()
                        elif hasattr(val, '__class__') and val.__class__.__name__ == 'Decimal':
                            val = float(val)
                        record[col] = val
                    rows.append(record)
                backup_data["tables"][table] = {"columns": cols, "rows": rows}
            except Exception:
                backup_data["tables"][table] = {"columns": [], "rows": []}

        conn.close()

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"AhlElsonaCoffee_backup_{timestamp}.json"
        backup_json = _json.dumps(backup_data, ensure_ascii=False, indent=2)

        # افتح Save dialog في thread منفصل عشان متبلوكش الـ server
        result = {"path": None, "error": None}
        def show_dialog():
            try:
                import tkinter as tk
                from tkinter import filedialog
                root = tk.Tk()
                root.withdraw()
                root.attributes('-topmost', True)
                save_path = filedialog.asksaveasfilename(
                    title="احفظ الباك آب فين؟",
                    initialfile=backup_filename,
                    defaultextension=".json",
                    filetypes=[("Backup JSON", "*.json"), ("All Files", "*.*")]
                )
                root.destroy()
                result["path"] = save_path
            except Exception as e:
                result["error"] = str(e)

        t = threading.Thread(target=show_dialog)
        t.start()
        t.join(timeout=60)

        if result["error"]:
            raise Exception(result["error"])
        if not result["path"]:
            return {"status": "cancelled", "message": "تم الإلغاء"}

        with open(result["path"], "w", encoding="utf-8") as f:
            f.write(backup_json)

        return {"status": "success", "message": f"✅ تم حفظ الباك آب في:\n{result['path']}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/restore")
async def restore_database(file: UploadFile = File(...)):
    """استعادة البيانات من ملف JSON باك آب"""
    import json as _json
    if not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="لازم ترفع ملف .json من الباك آب")
    try:
        content = await file.read()
        backup_data = _json.loads(content.decode("utf-8"))

        if backup_data.get("version") != 1:
            raise Exception("ملف الباك آب مش متوافق")

        conn = get_db_connection()
        cursor = conn.cursor()

        # الترتيب مهم عشان الـ foreign keys
        restore_order = [
            "[products_sc.suppliers]",
            "Branches",
            "[products_sc.Product]",
            "BranchStock",
            "[users_sc.Shifts]",
            "[sales_sc.Sold]",
            "Expenses",
            "Tawareed",
        ]

        for table in restore_order:
            tdata = backup_data["tables"].get(table)
            if not tdata or not tdata["rows"]:
                continue
            cols = tdata["columns"]
            # امسح البيانات القديمة
            cursor.execute(f"DELETE FROM {table}")
            # حاول تشغّل IDENTITY INSERT لو الجدول عنده identity column
            try:
                cursor.execute(f"SET IDENTITY_INSERT {table} ON")
                identity_on = True
            except Exception:
                identity_on = False

            col_str = ", ".join(f"[{c}]" for c in cols)
            placeholders = ", ".join("?" for _ in cols)
            for row in tdata["rows"]:
                vals = [row.get(c) for c in cols]
                cursor.execute(
                    f"INSERT INTO {table} ({col_str}) VALUES ({placeholders})",
                    vals
                )

            if identity_on:
                try:
                    cursor.execute(f"SET IDENTITY_INSERT {table} OFF")
                except Exception:
                    pass

        conn.commit()
        conn.close()
        return {"status": "success", "message": "✅ تم استعادة البيانات بنجاح"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




# ══════════════════════════════════════════════════════════════
#  WHATSAPP SETTINGS & REPORT
# ══════════════════════════════════════════════════════════════
from pydantic import BaseModel as PydanticBaseModel

class WhatsAppSettings(PydanticBaseModel):
    phone: str
    auto_on_tawareed: bool = False

@app.get("/whatsapp-settings")
def get_whatsapp_settings():
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("SELECT SettingValue FROM Settings WHERE SettingKey = 'whatsapp_phone'")
        row = cursor.fetchone()
        phone = row[0] if row else ""
        cursor.execute("SELECT SettingValue FROM Settings WHERE SettingKey = 'whatsapp_auto'")
        row2 = cursor.fetchone()
        auto = (row2[0] == "1") if row2 else False
        conn.close()
        return {"phone": phone, "auto_on_tawareed": auto}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/whatsapp-settings")
def save_whatsapp_settings(data: WhatsAppSettings):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        for key, val in [("whatsapp_phone", data.phone), ("whatsapp_auto", "1" if data.auto_on_tawareed else "0")]:
            cursor.execute("SELECT COUNT(*) FROM Settings WHERE SettingKey = ?", (key,))
            if cursor.fetchone()[0] > 0:
                cursor.execute("UPDATE Settings SET SettingValue = ? WHERE SettingKey = ?", (val, key))
            else:
                cursor.execute("INSERT INTO Settings (SettingKey, SettingValue) VALUES (?, ?)", (key, val))
        conn.commit(); conn.close()
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/whatsapp-report")
def get_whatsapp_report(branch: str = None):
    """يجيب نص الرسالة المجهزة لليوم"""
    try:
        conn = get_db_connection(); cursor = conn.cursor()

        last_twd = get_last_tawareed_time(cursor, branch)
        twd_filter_sales   = " AND s.SaleDate > ?"   if last_twd else ""
        twd_filter_expense = " AND CreatedAt > ?"     if last_twd else ""
        twd_param          = (last_twd,)              if last_twd else ()
        branch_filter      = " AND sh.Branch = ?"     if branch else ""
        params_b           = (branch,)                if branch else ()
        exp_branch_filter  = " AND Branch = ?"        if branch else ""

        cursor.execute(f"""
            SELECT ISNULL(SUM(s.Quantity * s.UnitPrice), 0), COUNT(DISTINCT s.SoldID)
            FROM [sales_sc.Sold] s
            LEFT JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
            {branch_filter}{twd_filter_sales}
        """, params_b + twd_param)
        r = cursor.fetchone()
        total_sales, invoice_count = round(float(r[0]), 2), int(r[1])

        cursor.execute(f"""
            SELECT ISNULL(SUM(Amount), 0) FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE) AND ExpenseType = 'Drawer'
            {exp_branch_filter}{twd_filter_expense}
        """, params_b + twd_param)
        drawer_expenses = round(float(cursor.fetchone()[0]), 2)

        cursor.execute(f"""
            SELECT Amount, Description FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE) AND ExpenseType = 'Drawer'
            {exp_branch_filter}{twd_filter_expense}
            ORDER BY CreatedAt ASC
        """, params_b + twd_param)
        drawer_list = [{"amount": round(float(r[0]), 2), "description": r[1] or "—"} for r in cursor.fetchall()]

        cursor.execute(f"""
            SELECT ISNULL(SUM(Amount), 0) FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE) AND ExpenseType = 'External'
            {exp_branch_filter}{twd_filter_expense}
        """, params_b + twd_param)
        external_expenses = round(float(cursor.fetchone()[0]), 2)

        cursor.execute(f"""
            SELECT Amount, Description FROM Expenses
            WHERE CAST(CreatedAt AS DATE) = CAST(GETDATE() AS DATE) AND ExpenseType = 'External'
            {exp_branch_filter}{twd_filter_expense}
            ORDER BY CreatedAt ASC
        """, params_b + twd_param)
        external_list = [{"amount": round(float(r[0]), 2), "description": r[1] or "—"} for r in cursor.fetchall()]

        # طرق الدفع
        cursor.execute(f"""
            SELECT s.PaymentMethod, SUM(s.Quantity * s.UnitPrice)
            FROM [sales_sc.Sold] s
            LEFT JOIN [users_sc.Shifts] sh ON s.ShiftID = sh.ShiftID
            WHERE CAST(s.SaleDate AS DATE) = CAST(GETDATE() AS DATE)
            {branch_filter}{twd_filter_sales}
            GROUP BY s.PaymentMethod ORDER BY 2 DESC
        """, params_b + twd_param)
        payments = cursor.fetchall()

        # ── آخر وردية (لمعرفة ميعاد الفتح والغلق) ──
        if branch:
            cursor.execute("""
                SELECT TOP 1 StartTime, EndTime, IsClosed, CashierName
                FROM [users_sc.Shifts]
                WHERE Branch = ?
                ORDER BY StartTime DESC
            """, (branch,))
        else:
            cursor.execute("""
                SELECT TOP 1 StartTime, EndTime, IsClosed, CashierName
                FROM [users_sc.Shifts]
                ORDER BY StartTime DESC
            """)
        shift_row = cursor.fetchone()
        shift_start = shift_row[0].strftime("%I:%M %p") if shift_row and shift_row[0] else None
        shift_end   = shift_row[1].strftime("%I:%M %p") if shift_row and shift_row[1] else None
        shift_open  = bool(shift_row[2] == 0) if shift_row else False
        shift_cashier = shift_row[3] if shift_row else None

        net_day = round(total_sales - drawer_expenses, 2)
        today = datetime.date.today().strftime("%Y/%m/%d")
        branch_label = f" - {branch}" if branch else ""
        conn.close()

        lines = [
            f"*تقرير اليوم{branch_label}*",
            f"{today}",
        ]
        if branch:
            lines.append(f"🏢 الفرع: {branch}")
        if shift_cashier:
            lines.append(f"👤 الكاشير: {shift_cashier}")
        if shift_start:
            lines.append(f"🕐 ميعاد فتح الوردية: {shift_start}")
        if shift_row:
            lines.append(f"🔒 ميعاد غلق الوردية: {shift_end if not shift_open else 'لسه مفتوحة ⏳'}")
        lines += [
            "──────────────────",
            f"إجمالي المبيعات: *{total_sales:,.2f} ج.م*",
            f"عدد الفواتير: {invoice_count}",
        ]
        if payments:
            lines.append("طرق الدفع:")
            for pm in payments:
                method = pm[0] or "كاش"
                lines.append(f"   • {method}: {round(float(pm[1]),2):,.2f} ج.م")
        lines.append("──────────────────")
        lines.append("مصاريف الدرج:")
        if drawer_list:
            for item in drawer_list:
                lines.append(f"   • {item['description']}: {item['amount']:,.2f} ج.م")
        else:
            lines.append("   لا توجد مصاريف درج")
        lines.append(f"إجمالي مصاريف الدرج: {drawer_expenses:,.2f} ج.م")
        lines.append("──────────────────")
        lines.append("المصاريف الخارجية:")
        if external_list:
            for item in external_list:
                lines.append(f"   • {item['description']}: {item['amount']:,.2f} ج.م")
        else:
            lines.append("   لا توجد مصاريف خارجية")
        lines.append(f"إجمالي المصاريف الخارجية: {external_expenses:,.2f} ج.م")
        lines += [
            "──────────────────",
            f"صافي اليوم: *{net_day:,.2f} ج.م*",
        ]
        if last_twd:
            lines.append("الأرقام بعد آخر توريد فقط")

        message = "\n".join(lines)
        return {"message": message}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ══════════════════════════════════════════════════════════════
#  STATIC FILES — يخدم ملفات HTML
# ══════════════════════════════════════════════════════════════
html_dir = os.path.join(os.path.dirname(__file__), "html")
if os.path.isdir(html_dir):
    app.mount("/", StaticFiles(directory=html_dir, html=True), name="static")

if __name__ == "__main__":
    import threading, time, webview

    def start_server():
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")

    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    time.sleep(1.5)  # انتظر السيرفر يشتغل

    webview.create_window(
        "☕ أهل السنة كوفي",
        "http://127.0.0.1:8000/login.html",
        width=1280,
        height=800,
        resizable=True,
        min_size=(800, 600)
    )
    webview.start()
