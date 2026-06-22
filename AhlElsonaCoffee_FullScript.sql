-- ============================================================
-- أهل السنة كوفي - سكريبت الداتابيز النظيف (v5)
-- شغّله مرة واحدة في SSMS وخلاص
-- ============================================================

USE master;
GO

-- حذف الداتابيز لو موجودة (لو عايز تبدأ من الأول)
IF EXISTS (SELECT name FROM sys.databases WHERE name = N'Ahl Elsona Coffee')
BEGIN
    ALTER DATABASE [Ahl Elsona Coffee] SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE [Ahl Elsona Coffee];
END
GO

-- إنشاء الداتابيز
CREATE DATABASE [Ahl Elsona Coffee]
COLLATE Arabic_CI_AS;
GO

USE [Ahl Elsona Coffee];
GO

-- ============================================================
-- السكيمات
-- ============================================================
CREATE SCHEMA [products_sc];
GO
CREATE SCHEMA [sales_sc];
GO
CREATE SCHEMA [users_sc];
GO

-- ============================================================
-- جدول الموردين
-- ============================================================
CREATE TABLE [products_sc.suppliers] (
    SupplierID  INT           PRIMARY KEY IDENTITY,
    Name        NVARCHAR(150) NOT NULL,
    Phone       NVARCHAR(20)  NOT NULL,
    Email       NVARCHAR(100) NOT NULL DEFAULT '',
    Address     NVARCHAR(255) DEFAULT ''
);
GO

-- ============================================================
-- جدول المنتجات
-- ============================================================
CREATE TABLE [products_sc.Product] (
    ProductID        INT            PRIMARY KEY IDENTITY,
    ProductName      NVARCHAR(150)  NOT NULL,
    UnitPrice        DECIMAL(10,2)  NOT NULL,
    Quantity_On_Hand DECIMAL(12,2)  NOT NULL DEFAULT 0,
    SupplierID       INT            NOT NULL DEFAULT 1,
    min_price        DECIMAL(10,2)  DEFAULT 0,
    FOREIGN KEY (SupplierID) REFERENCES [products_sc.suppliers](SupplierID)
);
GO

-- ============================================================
-- جدول الورديات (الدرج)
-- ============================================================
CREATE TABLE [users_sc.Shifts] (
    ShiftID     INT           PRIMARY KEY IDENTITY,
    Branch      NVARCHAR(100) NOT NULL DEFAULT N'الرئيسي',
    CashierName NVARCHAR(150) NOT NULL,
    StartTime   DATETIME      NOT NULL DEFAULT GETDATE(),
    EndTime     DATETIME      NULL,
    IsClosed    BIT           NOT NULL DEFAULT 0
);
GO

-- ============================================================
-- جدول البيع
-- ============================================================
CREATE TABLE [sales_sc.Sold] (
    SoldID        INT            PRIMARY KEY IDENTITY,
    Quantity      DECIMAL(12,2)  NOT NULL,
    UnitPrice     DECIMAL(10,2)  NOT NULL,
    EmployeeID    INT            NOT NULL DEFAULT 1,
    ProductID     INT            NOT NULL,
    ShiftID       INT            NULL,
    PaymentMethod NVARCHAR(50)   NOT NULL DEFAULT N'Cash',
    SaleDate      DATETIME       NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (ProductID) REFERENCES [products_sc.Product](ProductID),
    FOREIGN KEY (ShiftID)   REFERENCES [users_sc.Shifts](ShiftID)
);
GO

-- ============================================================
-- بيانات أولية: مورد واحد
-- ============================================================
INSERT INTO [products_sc.suppliers] (Name, Phone, Email, Address)
VALUES (N'Royal Herbs', '02 33622702', 'info@royalherbs.com', N'شبراماانت - مصر');
GO

-- ============================================================
-- المنتجات الكاملة
-- ============================================================
INSERT INTO [products_sc.Product] (ProductName, UnitPrice, Quantity_On_Hand, SupplierID, min_price) VALUES
-- بن حبوب (الكمية بالجرام)
(N'بن محوج فاتح',            400,  520000, 1, 400),
(N'بن محوج وسط',             400,  520000, 1, 400),
(N'بن وسط محوج',             530,  640000, 1, 530),
(N'بن سوبر فاتح محوج',       530,  640000, 1, 530),
(N'بن توليفه محوج',           580,  680000, 1, 580),
(N'بن عريس',                 850,  940000, 1, 850),
(N'بن ساده فاتح',             380,  480000, 1, 380),
(N'بن ساده وسط',              380,  480000, 1, 380),
(N'بن توليفه ساده',           530,  640000, 1, 530),
(N'بن كولومبي سايب',          600,  880000, 1, 600),
(N'بن حبشي سايب',             350,  600000, 1, 350),
(N'بن ارابيكا',               350,  600000, 1, 350),
(N'بن روبيستا',               380,  600000, 1, 380),
(N'بن برازيلي',               350,  600000, 1, 350),
(N'بن لوغاتيماله',            600,  800000, 1, 600),
(N'بن بندق قطع',              450,  560000, 1, 450),
(N'بن بندق بدون قطع',         480,  600000, 1, 480),
(N'بن فرنساوي',               460,  580000, 1, 460),
(N'بن شيكولاته بدون قطع',     460,  560000, 1, 460),
(N'بن شيكولاته قطع',          480,  600000, 1, 480),
(N'بن عربي',                  550,  700000, 1, 550),
(N'بن ساده غامق',             400,  520000, 1, 400),
(N'بن محوج غامق',             450,  580000, 1, 450),
(N'بن تخسيس',                 400,  640000, 1, 400),
(N'بن اخضر حصى',              400,  600000, 1, 400),
(N'بن حصى (حبوب)',            400,  480000, 1, 400),
(N'بن اسبريسو',               800,  940000, 1, 800),
-- مشروبات (الكمية بالقطعة/كوب)
(N'مشروب قهوه',               8,    500, 1, 8),
(N'مشروب قهوه فرنساوي',       15,   500, 1, 15),
(N'مشروب قهوه اسبريسو',       12,   500, 1, 12),
(N'مشروب قهوه بندق',          15,   500, 1, 15),
(N'مشروب قهوه اطعمه',         15,   500, 1, 15),
(N'مشروب كابتشينو',           15,   500, 1, 15),
(N'مشروب لاتيه',              15,   500, 1, 15),
(N'مشروب نسكافيه بحليب',      15,   500, 1, 15),
(N'مشروب كافي ميكس بالحليب',  15,   500, 1, 15),
(N'شاي كرك (انواعه)',         15,   500, 1, 15),
(N'مشروبات اعشاب (رويال)',    15,   500, 1, 7),
(N'مشروب سحلب',               15,   500, 1, 15),
(N'مشروب قرفه بالحليب',       15,   500, 1, 15),
(N'مشروب حلبه بالحليب',       15,   500, 1, 15),
-- كافي ميكس ونسكافيه (بالعبوة)
(N'كافي ميكس 2*1',            480,  200, 1, 480),
(N'كافي ميكس 3*1',            430,  200, 1, 430),
(N'نسكافيه بلاك',             1000, 100, 1, 1000),
-- مياه ومشروبات
(N'مياه معدنيه',              4.5,  200, 1, 4.5),
(N'V Cola وانواعه',           16,   100, 1, 16),
(N'TWIST',                    16,   100, 1, 16),
(N'عصير بيست',                6,    100, 1, 6),
(N'مشروب طاقه Volt',          10,   100, 1, 10),
-- بسكويت وحلويات
(N'بسكويت لاف',               4,    100, 1, 4),
(N'بسكويت بووو',              4,    100, 1, 4),
(N'بسكويت بليزو',             4,    100, 1, 4),
(N'كيكه Cake Time',           4,    100, 1, 4),
(N'بسكويت توداي',             8.5,  100, 1, 8.5),
(N'بسكويت بيسكريم',           8.5,  100, 1, 8.5),
(N'معمول طحان ساده',          4,    100, 1, 4),
(N'معمول طحان شيكولاته',      6,    100, 1, 6),
(N'بسكويت طحان',              4,    100, 1, 4),
(N'بسكويت جيسي',              2.5,  100, 1, 2.5),
(N'بسكويت كوفرتينا',          4,    100, 1, 4),
(N'كيكه تورتا',               4,    100, 1, 4),
(N'استرو',                    4,    100, 1, 4),
(N'تمور الطحان شيكولاته داكن',14,   100, 1, 14),
(N'تمرة الطحان',              3,    200, 1, 3),
-- علب جاهزة
(N'علبه كرك (انواعه)',        70,   50,  1, 70),
(N'علبه لاتيه مصر كافيه',    70,   50,  1, 70),
(N'علبه كوفي بريك',          70,   50,  1, 70);
GO

PRINT N'✅ تم إنشاء الداتابيز والجداول وإدخال البيانات بنجاح!';
GO

-- ============================================================
-- إضافة عمود الفئة للمنتجات
-- ============================================================
ALTER TABLE [products_sc.Product] ADD Category NVARCHAR(50) NOT NULL DEFAULT N'بن';
GO

UPDATE [products_sc.Product] SET Category = N'بن' WHERE ProductName LIKE N'%بن%';
UPDATE [products_sc.Product] SET Category = N'مشاريب' WHERE ProductName LIKE N'%مشروب%' OR ProductName LIKE N'%شاي%' OR ProductName LIKE N'%كابتشينو%' OR ProductName LIKE N'%لاتيه%' OR ProductName LIKE N'%نسكافيه%' OR ProductName LIKE N'%كافي ميكس%' OR ProductName LIKE N'%سحلب%' OR ProductName LIKE N'%قرفه%' OR ProductName LIKE N'%أعشاب%' OR ProductName LIKE N'%اعشاب%' OR ProductName LIKE N'%عصير%' OR ProductName LIKE N'%طاقه%' OR ProductName LIKE N'%Volt%';
UPDATE [products_sc.Product] SET Category = N'منتجات معلبة' WHERE ProductName LIKE N'%بسكويت%' OR ProductName LIKE N'%كيكه%' OR ProductName LIKE N'%معمول%' OR ProductName LIKE N'%تمور%' OR ProductName LIKE N'%تمره%' OR ProductName LIKE N'%استرو%' OR ProductName LIKE N'%كوفي بريك%' OR ProductName LIKE N'%علبه%' OR ProductName LIKE N'%Cake%';
GO
