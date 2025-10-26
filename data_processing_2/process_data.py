import pandas as pd
import numpy as np

# --- الخطوة 1: الاستخراج (Extract) ---
# قراءة ملف CSV الأصلي إلى DataFrame
# نستخدم try-except للتعامل مع أخطاء قراءة الملف
try:
    # استخدام encoding='utf-8' أو 'latin1' قد يحل مشاكل قراءة بعض الأحرف
    df_original = pd.read_csv('greenspotdataset.csv', encoding='utf-8')
    print("تم قراءة الملف الأصلي بنجاح.")
except FileNotFoundError:
    print("خطأ: لم يتم العثور على ملف 'greenspotdataset.csv'. تأكد من وجوده في نفس المجلد.")
    exit()


# --- الخطوة 2: التحويل (Transform) ---

# --- 2.1: تنظيف أولي للبيانات ---
# إعادة تسمية الأعمدة لتسهيل التعامل معها (إزالة المسافات والرموز)
df_original.columns = [
    'item_num', 'description', 'quantity_on_hand', 'cost', 'purchase_date', 
    'vendor', 'price', 'date_sold', 'cust_id', 'quantity_sold', 
    'item_type', 'location', 'unit'
]

# تحويل أعمدة التواريخ إلى نوع بيانات التاريخ الصحيح
df_original['purchase_date'] = pd.to_datetime(df_original['purchase_date'], errors='coerce')
df_original['date_sold'] = pd.to_datetime(df_original['date_sold'], errors='coerce')

# تحويل الأعمدة الرقمية إلى أرقام، مع تحويل الأخطاء إلى NaN (Not a Number)
numeric_cols = ['cost', 'price', 'cust_id', 'quantity_sold']
for col in numeric_cols:
    df_original[col] = pd.to_numeric(df_original[col], errors='coerce')

print("تم الانتهاء من التنظيف الأولي.")


# --- 2.2: إنشاء جداول الأبعاد (Dimension Tables) ---

# أ) جدول المنتجات (Products)
# نختار الأعمدة المتعلقة بالمنتج ونزيل أي تكرار بناءً على رقم المنتج
products_df = df_original[['item_num', 'description', 'item_type', 'unit']].copy()
products_df.dropna(subset=['item_num'], inplace=True) # إزالة الصفوف الفارغة
products_df.drop_duplicates(subset='item_num', keep='first', inplace=True)
products_df.rename(columns={'item_num': 'ProductID'}, inplace=True)
products_df['ProductID'] = products_df['ProductID'].astype(int) # تحويل ID إلى عدد صحيح
print("تم إنشاء جدول المنتجات.")

# ب) جدول الموردين (Vendors)
# نختار عمود الموردين، نزيل التكرار والقيم الفارغة
vendors_df = df_original[['vendor']].copy()
vendors_df.dropna(inplace=True)
vendors_df.drop_duplicates(inplace=True)
vendors_df.rename(columns={'vendor': 'VendorName'}, inplace=True)
# إضافة المفتاح الأساسي (VendorID)
vendors_df.insert(0, 'VendorID', range(1, 1 + len(vendors_df)))
print("تم إنشاء جدول الموردين.")

# ج) جدول العملاء (Customers)
# نختار عمود العملاء، نزيل التكرار والقيم الفارغة
customers_df = df_original[['cust_id']].copy()
customers_df['dummy_column'] = 'temp'
customers_df.dropna(inplace=True)
customers_df.drop_duplicates(inplace=True)
customers_df.rename(columns={'cust_id': 'CustomerID'}, inplace=True)
# (ب) استخراج قائمة أرقام المنتجات الموجودة فعلاً
existing_product_ids = products_df['ProductID'].unique()
#customers_df['CustomerID'] = customers_df['CustomerID'].astype(int) # تحويل ID إلى عدد صحيح
print("تم إنشاء جدول العملاء.")


# --- 2.3: إنشاء جداول المعاملات (Transaction Tables) ---

# أ) جدول المبيعات (Sales)
# نختار فقط الصفوف التي تحتوي على تاريخ بيع (علامة على أنها عملية بيع)
sales_df = df_original[df_original['date_sold'].notna()].copy()
# نختار الأعمدة المطلوبة
sales_df = sales_df[['item_num', 'cust_id', 'date_sold', 'quantity_sold', 'price']]
# إعادة تسمية الأعمدة لتطابق تصميم قاعدة البيانات
sales_df.rename(columns={
    'item_num': 'ProductID',
    'cust_id': 'CustomerID',
    'date_sold': 'DateSold',
    'quantity_sold': 'QuantitySold',
    'price': 'PricePerUnit'
}, inplace=True)
# التأكد من أن الأعمدة من النوع الصحيح (عدد صحيح)
sales_df['ProductID'] = sales_df['ProductID'].astype(int)
sales_df['CustomerID'] = sales_df['CustomerID'].fillna(0)
sales_df['CustomerID'] = sales_df['CustomerID'].astype(int)
# (ج) فلترة المبيعات لتشمل فقط المنتجات الموجودة
sales_df = sales_df[sales_df['ProductID'].isin(existing_product_ids)]
#sales_df['CustomerID'] = sales_df['CustomerID'].astype('int64')
# إضافة مفتاح أساسي لجدول المبيعات
sales_df.insert(0, 'SaleID', range(1, 1 + len(sales_df)))
print("تم إنشاء جدول المبيعات.")


# ب) جدول المشتريات (Purchases)
# نختار فقط الصفوف التي تحتوي على تاريخ شراء
purchases_df = df_original[df_original['purchase_date'].notna()].copy()
# الربط (Merge/Join) مع جدول الموردين للحصول على VendorID
# هذا يترجم اسم المورد إلى رقم ID الخاص به
purchases_df = pd.merge(purchases_df, vendors_df, left_on='vendor', right_on='VendorName', how='left')
# نختار الأعمدة المطلوبة
purchases_df = purchases_df[['item_num', 'VendorID', 'purchase_date', 'quantity_on_hand', 'cost']]
# إعادة تسمية الأعمدة
purchases_df.rename(columns={
    'item_num': 'ProductID',
    'purchase_date': 'PurchaseDate',
    'quantity_on_hand': 'QuantityPurchased', # افتراض أن هذه هي الكمية المشتراة
    'cost': 'CostPerUnit'
}, inplace=True)
# التأكد من أن الأعمدة من النوع الصحيح
purchases_df['ProductID'] = purchases_df['ProductID'].astype(int)
# إضافة مفتاح أساسي لجدول المشتريات
purchases_df.insert(0, 'PurchaseID', range(1, 1 + len(purchases_df)))
print("تم إنشاء جدول المشتريات.")


# --- الخطوة 3: التحميل (Load) ---
# حفظ كل DataFrame نظيف في ملف CSV منفصل
# index=False يمنع Pandas من كتابة فهرس الصفوف في الملف
try:
    products_df.to_csv('products.csv', index=False, encoding='utf-8')
    vendors_df.to_csv('vendors.csv', index=False, encoding='utf-8')
    customers_df.to_csv('customers.csv', index=False, encoding='utf-8')
    sales_df.to_csv('sales.csv', index=False, encoding='utf-8')
    purchases_df.to_csv('purchases.csv', index=False, encoding='utf-8')
    print("\nتم حفظ جميع الملفات الخمسة النظيفة بنجاح!")
    print("الملفات هي: products.csv, vendors.csv, customers.csv, sales.csv, purchases.csv")
except Exception as e:
    print(f"\nحدث خطأ أثناء حفظ الملفات: {e}")

