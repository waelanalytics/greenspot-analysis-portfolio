select*from vendor;
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE sales;
TRUNCATE TABLE purchases;
TRUNCATE TABLE products;
TRUNCATE TABLE customers;
TRUNCATE TABLE vendor;
SET FOREIGN_KEY_CHECKS = 1;
TRUNCATE TABLE customers;

SET FOREIGN_KEY_CHECKS = 0; -- الخطوة 1: تعطيل مؤقت لفحص العلاقات

TRUNCATE TABLE sales;       -- الخطوة 2: إفراغ الجداول (الابن أولاً)
TRUNCATE TABLE purchases;
TRUNCATE TABLE products;
TRUNCATE TABLE customers;
TRUNCATE TABLE vendor;

SET FOREIGN_KEY_CHECKS = 1; -- الخطوة 3: إعادة تفعيل فحص العلاقات
SELECT COUNT(*) FROM sales;
SELECT *
FROM sales
LIMIT 10;
SELECT
    s.SaleID,
    p.ProductName,
    s.QuantitySold,
    s.PricePerUnit
FROM
    sales AS s
JOIN
    products AS p ON s.ProductID = p.ProductID
LIMIT 10;

select*from products limit 1;

SELECT
    s.SaleID,
    p.Description,  -- <-- هنا التصحيح
    s.QuantitySold,
    s.PricePerUnite
FROM
    sales AS s
JOIN
    products AS p ON s.ProductID = p.ProductID
LIMIT 10;

SELECT * FROM sales LIMIT 1;
SELECT
    s.SaleID,
    p.Description,
    s.QuantitySold,
    s.priceperUnite  -- <-- هنا التصحيح النهائي
FROM
    sales AS s
JOIN
    products AS p ON s.products_productsID = p.ProductID -- <-- تأكد من أن هذا هو اسم عمود المفتاح الخارجي الصحيح
LIMIT 10;

SELECT
    s.SaleID,
    s.datesold,
    c.CustomerID,  -- <-- اسم العميل (تحقق من الاسم في جدول customers)
    p.Description,
    s.QuantitySold,
    s.priceperUnite
FROM
    sales AS s
JOIN
    products AS p ON s.products_productsID = p.ProductID
JOIN
    customers AS c ON s.Customers_CustomersID = c.CustomerID -- <-- تحقق من أسماء أعمدة الربط
-- هل نحتاج لربط جدول الموردين هنا؟ (سؤال للتفكير)
LIMIT 20;

SELECT
    pu.PurchaseID,
    pu.purchasesdate,
    p.Description AS ProductName, -- اسم المنتج
    v.VendorName,                 -- اسم المورد
    pu.quantitypurchased,                -- الكمية المشتراة
    pu.costperUnite                       -- تكلفة الشراء
FROM
    purchases AS pu
JOIN
    products AS p ON pu.ProductID = p.ProductID
JOIN
    vendor AS v ON pu.VendorID = v.VendorID
ORDER BY
    pu.PurchaseDate DESC -- ترتيب النتائج من الأحدث إلى الأقدم
LIMIT 20;
select*from products;
select*from purchases;
SELECT
    pu.PurchaseID,
    pu.purchasesdate,
    p.Description AS ProductName,
    v.VendorName,
    pu.quantitypurchased,
    pu.costperUnite
FROM
    purchases AS pu
JOIN
    products AS p ON pu.products_productsID = p.ProductID -- <-- التصحيح الأول هنا
JOIN
    vendor AS v ON pu.vendor_vendorID = v.VendorID       -- <-- التصحيح الثاني هنا
ORDER BY
    pu.purchasesdate desc
LIMIT 20;
