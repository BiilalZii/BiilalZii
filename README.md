# تطبيق إدارة الخدمات الاجتماعية للموظفين

تطبيق ويب كامل لإدارة قسم الخدمات الاجتماعية للموظفين (قروض بدون فوائد + منح غير مستردة).

## المميزات

- إدارة الموظفين (إضافة / تعديل / حذف)
- **القروض بدون فوائد**:
  - سلف نقدية تُسدد على 10 أشهر
  - قروض شراء مستلزمات بالأقساط
- **المنح غير المستردة**:
  - ولادة طفل
  - ختان طفل
  - زواج الموظف
  - وفاة والد/والدة أو أحد الأبناء
  - العمرة
  - الحج
- واجهة عربية كاملة (RTL)
- قاعدة بيانات SQLite

---

## طريقة الرفع على GitHub

### 1. إنشاء مستودع جديد على GitHub
1. ادخل إلى [https://github.com/new](https://github.com/new)
2. اختر اسماً للمستودع (مثلاً: `social-services-app`)
3. اجعله **Public**
4. لا تختر أي خيار إضافي (لا README)
5. اضغط **Create repository**

### 2. رفع الملفات من جهازك

افتح الطرفية (Terminal) في مجلد المشروع ثم نفّذ:

```bash
git init
git add .
git commit -m "أول رفع لتطبيق الخدمات الاجتماعية"
git branch -M main
git remote add origin https://github.com/USERNAME/social-services-app.git
git push -u origin main
```

> استبدل `USERNAME` باسم حسابك على GitHub.

---

## النشر على Render (مجاني)

1. ادخل إلى [https://render.com](https://render.com) وسجّل حساباً.
2. اضغط **New → Web Service**
3. اربط حساب GitHub واختر المستودع `social-services-app`
4. الإعدادات:
   - **Name**: أي اسم تريده
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
5. اضغط **Create Web Service**

بعد دقائق ستحصل على رابط عام مثل:  
`https://social-services-xxxx.onrender.com`

---

## التشغيل المحلي

```bash
pip install -r requirements.txt
python app.py
```

ثم افتح: http://127.0.0.1:5000

---

## هيكل المشروع

```
social_services_app/
├── app.py
├── requirements.txt
├── Procfile
├── runtime.txt
├── .gitignore
├── README.md
└── templates/
    ├── base.html
    ├── index.html
    ├── employees.html
    ├── employee_form.html
    ├── credits.html
    ├── credit_form.html
    ├── aides.html
    ├── aide_form.html
    ├── aide_types.html
    └── aide_type_form.html
```
