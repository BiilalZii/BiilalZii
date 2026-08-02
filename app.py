# -*- coding: utf-8 -*-
"""
تطبيق إدارة قسم الخدمات الاجتماعية للموظفين
Employee Social Services Management System
"""

from flask import Flask, render_template, request, redirect, url_for, flash, g
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "social_services_secret_key_2026"

DATABASE = os.path.join(os.path.dirname(__file__), "social_services.db")


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS Employee (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Sex TEXT CHECK(Sex IN ('ذكر', 'أنثى')),
            RIP TEXT,
            Name_AR TEXT
        );

        CREATE TABLE IF NOT EXISTS AIDE_TYPE (
            Type_AIDE TEXT PRIMARY KEY,
            Value REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS Credit (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID INTEGER NOT NULL,
            Type_Credit TEXT NOT NULL,
            Montant REAL NOT NULL,
            N_check TEXT,
            D_check TEXT,
            Months INTEGER DEFAULT 10,
            Status TEXT DEFAULT 'نشط',
            Created_At TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (Employee_ID) REFERENCES Employee(ID) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS AIDE (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID INTEGER NOT NULL,
            Type_AIDE TEXT NOT NULL,
            Type_Doc TEXT,
            N_Doc TEXT,
            Date_Doc TEXT,
            Montant REAL,
            Status TEXT DEFAULT 'مقبول',
            Created_At TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (Employee_ID) REFERENCES Employee(ID) ON DELETE CASCADE,
            FOREIGN KEY (Type_AIDE) REFERENCES AIDE_TYPE(Type_AIDE)
        );
    """)

    # إدراج أنواع المنح الافتراضية
    types = [
        ("ولادة طفل", 0),
        ("ختان طفل", 0),
        ("زواج الموظف", 0),
        ("وفاة والد أو والدة", 0),
        ("وفاة أحد الأبناء", 0),
        ("عمرة", 0),
        ("حج", 0),
    ]
    for t, v in types:
        db.execute(
            "INSERT OR IGNORE INTO AIDE_TYPE (Type_AIDE, Value) VALUES (?, ?)",
            (t, v)
        )
    db.commit()


# ==================== الصفحة الرئيسية ====================
@app.route("/")
def index():
    db = get_db()
    stats = {
        "employees": db.execute("SELECT COUNT(*) FROM Employee").fetchone()[0],
        "credits": db.execute("SELECT COUNT(*) FROM Credit WHERE Status='نشط'").fetchone()[0],
        "aides": db.execute("SELECT COUNT(*) FROM AIDE").fetchone()[0],
        "total_credit": db.execute("SELECT COALESCE(SUM(Montant),0) FROM Credit WHERE Status='نشط'").fetchone()[0],
        "total_aide": db.execute("SELECT COALESCE(SUM(Montant),0) FROM AIDE").fetchone()[0],
    }
    return render_template("index.html", stats=stats)


# ==================== الموظفين ====================
@app.route("/employees")
def employees():
    db = get_db()
    rows = db.execute("SELECT * FROM Employee ORDER BY ID DESC").fetchall()
    return render_template("employees.html", employees=rows)


@app.route("/employees/add", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        sex = request.form.get("sex")
        rip = request.form.get("rip", "").strip()
        name_ar = request.form.get("name_ar", "").strip()

        if not name:
            flash("الاسم مطلوب", "danger")
            return redirect(url_for("add_employee"))

        db = get_db()
        db.execute(
            "INSERT INTO Employee (Name, Sex, RIP, Name_AR) VALUES (?, ?, ?, ?)",
            (name, sex, rip, name_ar)
        )
        db.commit()
        flash("تم إضافة الموظف بنجاح", "success")
        return redirect(url_for("employees"))

    return render_template("employee_form.html", employee=None)


@app.route("/employees/edit/<int:id>", methods=["GET", "POST"])
def edit_employee(id):
    db = get_db()
    employee = db.execute("SELECT * FROM Employee WHERE ID=?", (id,)).fetchone()
    if not employee:
        flash("الموظف غير موجود", "danger")
        return redirect(url_for("employees"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        sex = request.form.get("sex")
        rip = request.form.get("rip", "").strip()
        name_ar = request.form.get("name_ar", "").strip()

        db.execute(
            "UPDATE Employee SET Name=?, Sex=?, RIP=?, Name_AR=? WHERE ID=?",
            (name, sex, rip, name_ar, id)
        )
        db.commit()
        flash("تم تعديل بيانات الموظف", "success")
        return redirect(url_for("employees"))

    return render_template("employee_form.html", employee=employee)


@app.route("/employees/delete/<int:id>")
def delete_employee(id):
    db = get_db()
    db.execute("DELETE FROM Employee WHERE ID=?", (id,))
    db.commit()
    flash("تم حذف الموظف", "success")
    return redirect(url_for("employees"))


# ==================== القروض (Credit) ====================
@app.route("/credits")
def credits():
    db = get_db()
    rows = db.execute("""
        SELECT c.*, e.Name, e.Name_AR
        FROM Credit c
        JOIN Employee e ON c.Employee_ID = e.ID
        ORDER BY c.ID DESC
    """).fetchall()
    return render_template("credits.html", credits=rows)


@app.route("/credits/add", methods=["GET", "POST"])
def add_credit():
    db = get_db()
    employees = db.execute("SELECT ID, Name, Name_AR FROM Employee ORDER BY Name").fetchall()

    if request.method == "POST":
        emp_id = request.form.get("employee_id")
        type_credit = request.form.get("type_credit")
        montant = request.form.get("montant")
        n_check = request.form.get("n_check", "").strip()
        d_check = request.form.get("d_check", "").strip()
        months = request.form.get("months", 10)

        if not emp_id or not type_credit or not montant:
            flash("يرجى ملء جميع الحقول المطلوبة", "danger")
            return redirect(url_for("add_credit"))

        db.execute("""
            INSERT INTO Credit (Employee_ID, Type_Credit, Montant, N_check, D_check, Months)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (emp_id, type_credit, float(montant), n_check, d_check, int(months)))
        db.commit()
        flash("تم تسجيل القرض بنجاح", "success")
        return redirect(url_for("credits"))

    return render_template("credit_form.html", employees=employees, credit=None)


@app.route("/credits/edit/<int:id>", methods=["GET", "POST"])
def edit_credit(id):
    db = get_db()
    credit = db.execute("SELECT * FROM Credit WHERE ID=?", (id,)).fetchone()
    if not credit:
        flash("القرض غير موجود", "danger")
        return redirect(url_for("credits"))

    employees = db.execute("SELECT ID, Name, Name_AR FROM Employee ORDER BY Name").fetchall()

    if request.method == "POST":
        emp_id = request.form.get("employee_id")
        type_credit = request.form.get("type_credit")
        montant = request.form.get("montant")
        n_check = request.form.get("n_check", "").strip()
        d_check = request.form.get("d_check", "").strip()
        months = request.form.get("months", 10)
        status = request.form.get("status")

        db.execute("""
            UPDATE Credit SET Employee_ID=?, Type_Credit=?, Montant=?, N_check=?, D_check=?, Months=?, Status=?
            WHERE ID=?
        """, (emp_id, type_credit, float(montant), n_check, d_check, int(months), status, id))
        db.commit()
        flash("تم تعديل القرض", "success")
        return redirect(url_for("credits"))

    return render_template("credit_form.html", employees=employees, credit=credit)


@app.route("/credits/delete/<int:id>")
def delete_credit(id):
    db = get_db()
    db.execute("DELETE FROM Credit WHERE ID=?", (id,))
    db.commit()
    flash("تم حذف القرض", "success")
    return redirect(url_for("credits"))


# ==================== المنح (AIDE) ====================
@app.route("/aides")
def aides():
    db = get_db()
    rows = db.execute("""
        SELECT a.*, e.Name, e.Name_AR
        FROM AIDE a
        JOIN Employee e ON a.Employee_ID = e.ID
        ORDER BY a.ID DESC
    """).fetchall()
    return render_template("aides.html", aides=rows)


@app.route("/aides/add", methods=["GET", "POST"])
def add_aide():
    db = get_db()
    employees = db.execute("SELECT ID, Name, Name_AR FROM Employee ORDER BY Name").fetchall()
    aide_types = db.execute("SELECT * FROM AIDE_TYPE ORDER BY Type_AIDE").fetchall()

    if request.method == "POST":
        emp_id = request.form.get("employee_id")
        type_aide = request.form.get("type_aide")
        type_doc = request.form.get("type_doc", "").strip()
        n_doc = request.form.get("n_doc", "").strip()
        date_doc = request.form.get("date_doc", "").strip()
        montant = request.form.get("montant") or 0

        if not emp_id or not type_aide:
            flash("يرجى ملء الحقول المطلوبة", "danger")
            return redirect(url_for("add_aide"))

        db.execute("""
            INSERT INTO AIDE (Employee_ID, Type_AIDE, Type_Doc, N_Doc, Date_Doc, Montant)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (emp_id, type_aide, type_doc, n_doc, date_doc, float(montant)))
        db.commit()
        flash("تم تسجيل المنحة بنجاح", "success")
        return redirect(url_for("aides"))

    return render_template("aide_form.html", employees=employees, aide_types=aide_types, aide=None)


@app.route("/aides/edit/<int:id>", methods=["GET", "POST"])
def edit_aide(id):
    db = get_db()
    aide = db.execute("SELECT * FROM AIDE WHERE ID=?", (id,)).fetchone()
    if not aide:
        flash("المنحة غير موجودة", "danger")
        return redirect(url_for("aides"))

    employees = db.execute("SELECT ID, Name, Name_AR FROM Employee ORDER BY Name").fetchall()
    aide_types = db.execute("SELECT * FROM AIDE_TYPE ORDER BY Type_AIDE").fetchall()

    if request.method == "POST":
        emp_id = request.form.get("employee_id")
        type_aide = request.form.get("type_aide")
        type_doc = request.form.get("type_doc", "").strip()
        n_doc = request.form.get("n_doc", "").strip()
        date_doc = request.form.get("date_doc", "").strip()
        montant = request.form.get("montant") or 0
        status = request.form.get("status")

        db.execute("""
            UPDATE AIDE SET Employee_ID=?, Type_AIDE=?, Type_Doc=?, N_Doc=?, Date_Doc=?, Montant=?, Status=?
            WHERE ID=?
        """, (emp_id, type_aide, type_doc, n_doc, date_doc, float(montant), status, id))
        db.commit()
        flash("تم تعديل المنحة", "success")
        return redirect(url_for("aides"))

    return render_template("aide_form.html", employees=employees, aide_types=aide_types, aide=aide)


@app.route("/aides/delete/<int:id>")
def delete_aide(id):
    db = get_db()
    db.execute("DELETE FROM AIDE WHERE ID=?", (id,))
    db.commit()
    flash("تم حذف المنحة", "success")
    return redirect(url_for("aides"))


# ==================== أنواع المنح ====================
@app.route("/aide-types")
def aide_types():
    db = get_db()
    rows = db.execute("SELECT * FROM AIDE_TYPE ORDER BY Type_AIDE").fetchall()
    return render_template("aide_types.html", types=rows)


@app.route("/aide-types/edit/<type_aide>", methods=["GET", "POST"])
def edit_aide_type(type_aide):
    db = get_db()
    t = db.execute("SELECT * FROM AIDE_TYPE WHERE Type_AIDE=?", (type_aide,)).fetchone()
    if not t:
        flash("النوع غير موجود", "danger")
        return redirect(url_for("aide_types"))

    if request.method == "POST":
        value = request.form.get("value") or 0
        db.execute("UPDATE AIDE_TYPE SET Value=? WHERE Type_AIDE=?", (float(value), type_aide))
        db.commit()
        flash("تم تحديث قيمة المنحة", "success")
        return redirect(url_for("aide_types"))

    return render_template("aide_type_form.html", t=t)


# تهيئة قاعدة البيانات عند التشغيل
with app.app_context():
    init_db()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("=" * 50)
    print("  تطبيق إدارة الخدمات الاجتماعية للموظفين")
    print(f"  افتح المتصفح على: http://127.0.0.1:{port}")
    print("=" * 50)
    app.run(debug=False, host="0.0.0.0", port=port)
