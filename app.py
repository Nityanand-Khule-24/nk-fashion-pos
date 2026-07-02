import os
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, send_file
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# --- Configurations ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SECRET_KEY'] = 'nk_fashion_super_secret_key_2026'
app.config['DATABASE_FILE'] = os.path.join(BASE_DIR, 'database.db')
app.config['SCHEMA_FILE'] = os.path.join(BASE_DIR, 'database', 'schema.sql')

def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE_FILE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Forces schema execution, applies table updates, and seeds an admin account if missing."""
    print("⚡ Synchronizing database structural tables...")
    try:
        conn = sqlite3.connect(app.config['DATABASE_FILE'])
        with open(app.config['SCHEMA_FILE'], 'r') as f:
            schema_script = f.read()
            
        conn.executescript(schema_script)
        conn.commit()
        
        # 🩹 LIVE PATCH ENGINE: Safely inject loyalty_balance if missing
        try:
            conn.execute("ALTER TABLE customers ADD COLUMN loyalty_balance INTEGER DEFAULT 0;")
            conn.commit()
            print("📈 Migration Alert: 'loyalty_balance' ledger column successfully appended to active table structures!")
        except sqlite3.OperationalError:
            # If the column already exists, SQLite throws an error which we can safely ignore
            pass

        # ⚙️ Safely provision system settings configuration infrastructure table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                store_name TEXT DEFAULT 'NK FASHION',
                store_address TEXT DEFAULT '123 Retail Lane, Fashion Hub',
                store_phone TEXT DEFAULT '+91 98765 43210',
                receipt_footer_thanks TEXT DEFAULT 'Thank You for Shopping! ✨',
                receipt_footer_policy TEXT DEFAULT 'Exchange valid within 7 days with bill.'
            );
        """)
        conn.execute("INSERT OR IGNORE INTO system_settings (id) VALUES (1);")
        conn.commit()

        # 👑 Auto-seed a default administrator if zero users exist
        cursor = conn.cursor()
        user_check = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if user_check == 0:
            print("👤 No user records detected. Provisioning default admin account...")
            hashed_pw = generate_password_hash("admin123")
            cursor.execute("""
                INSERT INTO users (username, password_hash, role) 
                VALUES (?, ?, ?)
            """, ("admin", hashed_pw, "admin"))
            conn.commit()
            print("🔑 Default Admin Seeded -> Username: admin | Password: admin123")
            
        cursor.close()
        conn.close()
        print("✅ Database check complete. All retail tables verified online!")
    except Exception as e:
        print(f"❌ Critical Database Boot Error: {e}")

# --- 🛡️ Authentication Gatekeeper Decorator ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access the system platform.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- System Auth & Core Routes ---

@app.route('/', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            # Write identity tokens into server session storage instance
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password security configuration.", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()  # 🧼 Destroys your login session data tokens instantly
    flash("Logged out successfully.", "info")
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    
    # 1. 💰 Real Today's Sales Calculation (Sum of bills created today)
    # Uses SQLite date() function to match current day
    today_sales_row = conn.execute("""
        SELECT COALESCE(SUM(grand_total), 0) FROM bills 
        WHERE date(created_at) = date('now', 'localtime')
    """).fetchone()
    today_sales = today_sales_row[0]

    # 2. 🛒 Real Today's Orders Count
    today_orders_row = conn.execute("""
        SELECT COUNT(*) FROM bills 
        WHERE date(created_at) = date('now', 'localtime')
    """).fetchone()
    today_orders = today_orders_row[0]

    # 3. 👥 Real Customers & Products Counters
    total_products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    total_customers = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    
    # 4. 🚨 Real Low Stock Alerts (Count variants where stock is 5 units or below)
    low_stock_count = conn.execute("""
        SELECT COUNT(*) FROM product_variants WHERE stock_qty <= 5
    """).fetchone()[0]
    
    # 5. 📜 Real Recent Bills Data Matrix
    recent_bills = conn.execute("""
        SELECT bill_number, payment_mode, created_at, grand_total 
        FROM bills 
        ORDER BY created_at DESC LIMIT 5
    """).fetchall()
    
    conn.close()
    
    return render_template(
        'dashboard.html', 
        today_sales=today_sales,
        today_orders=today_orders,
        total_products=total_products, 
        total_customers=total_customers, 
        low_stock_count=low_stock_count,
        recent_bills=recent_bills
    )

@app.route('/billing')
@login_required
def billing():
    return render_template('billing.html')

@app.route('/products', methods=['GET', 'POST'])
@login_required
def products():
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form.get('name')
        barcode_input = request.form.get('barcode', '').strip()
        barcode = barcode_input if barcode_input else None
        category_id = request.form.get('category_id')
        base_price = request.form.get('base_price')
        gst_percent = request.form.get('gst_percent', 18.00)
        
        size = request.form.get('size', 'M')
        color = request.form.get('color', 'Universal')
        stock_qty = request.form.get('stock_qty', 0)
        
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO products (barcode, name, category_id, base_price, gst_percent)
                VALUES (?, ?, ?, ?, ?)
            """, (barcode, name, category_id, base_price, gst_percent))
            product_id = cursor.lastrowid
            
            cursor.execute("""
                INSERT INTO product_variants (product_id, size, color, stock_qty)
                VALUES (?, ?, ?, ?)
            """, (product_id, size, color, stock_qty))
            conn.commit()
            flash("Product catalog profile committed successfully.", "success")
        except sqlite3.IntegrityError:
            conn.rollback()
            flash(f"Database Conflict: Barcode '{barcode_input}' already exists!", "danger")
        finally:
            cursor.close()
        return redirect(url_for('products'))

    # --- 📈 LIVE METRICS CALCULATIONS ---
    # 1. Unique Base SKUs (Total distinct products)
    unique_skus = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]

    # 2. Active Categories count (Assuming categories are tracked by unique IDs used in products)
    active_categories = conn.execute("SELECT COUNT(DISTINCT category_id) FROM products").fetchone()[0] or 0

    # 3. Out of Stock Variants (Count where stock is 0)
    out_of_stock = conn.execute("SELECT COUNT(*) FROM product_variants WHERE stock_qty <= 0").fetchone()[0]

    # 4. Main Products List Query
    try:
        query = """
            SELECT p.id, p.barcode, p.name, p.base_price, p.gst_percent, p.category_id,
                   GROUP_CONCAT(v.size || ' / ' || v.color || ': ' || v.stock_qty || ' units', ' | ') as variants_summary
            FROM products p
            LEFT JOIN product_variants v ON p.id = v.product_id
            GROUP BY p.id
            ORDER BY p.id DESC
        """
        all_products = conn.execute(query).fetchall()
    finally:
        conn.close()
        
    return render_template(
        'products.html', 
        products=all_products,
        unique_skus=unique_skus,
        active_categories=active_categories,
        out_of_stock=out_of_stock
    )

# --- 🔄 EDIT PRODUCT RECORD ROUTE ---
@app.route('/products/edit/<int:product_id>', methods=['POST'])
@login_required
def edit_product(product_id):
    name = request.form.get('name')
    barcode_input = request.form.get('barcode', '').strip()
    barcode = barcode_input if barcode_input else None
    base_price = request.form.get('base_price')
    gst_percent = request.form.get('gst_percent')

    conn = get_db_connection()
    try:
        conn.execute("""
            UPDATE products 
            SET name = ?, barcode = ?, base_price = ?, gst_percent = ?
            WHERE id = ?
        """, (name, barcode, base_price, gst_percent, product_id))
        conn.commit()
        flash("Product configuration updated successfully.", "success")
    except sqlite3.IntegrityError:
        flash("Operational Abort: Barcode conflict detected.", "danger")
    finally:
        conn.close()
    return redirect(url_for('products'))

# --- ❌ DELETE PRODUCT RECORD ROUTE ---
@app.route('/products/delete/<int:product_id>', methods=['POST'])
@login_required
def delete_product(product_id):
    conn = get_db_connection()
    try:
        # Clear child product variants dependencies first to satisfy database health checks
        conn.execute("DELETE FROM product_variants WHERE product_id = ?", (product_id,))
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        flash("Product record purged permanently from tracking nodes.", "warning")
    except Exception as e:
        conn.rollback()
        flash(f"System error during drop execution: {str(e)}", "danger")
    finally:
        conn.close()
    return redirect(url_for('products'))

@app.route('/inventory', methods=['GET', 'POST'])
@login_required
def inventory():
    conn = get_db_connection()
    
    # 1. Handle Quick Stock Increment Adjustments via Post
    if request.method == 'POST':
        variant_id = request.form.get('variant_id')
        new_stock = request.form.get('stock_qty')
        if variant_id and new_stock is not None:
            conn.execute("UPDATE product_variants SET stock_qty = ? WHERE id = ?", (new_stock, variant_id))
            conn.commit()
            flash("Inventory stock level synchronized successfully.", "success")
        return redirect(url_for('inventory'))

    # 2. 📊 Calculate Total Dynamic Stock Valuation (Sum of product base_price * variant stock_qty)
    total_value_row = conn.execute("""
        SELECT COALESCE(SUM(p.base_price * v.stock_qty), 0) 
        FROM products p
        JOIN product_variants v ON p.id = v.product_id
    """).fetchone()
    total_value = total_value_row[0]

    # 3. 📦 Total Units Count across all variant cards
    total_units = conn.execute("SELECT COALESCE(SUM(stock_qty), 0) FROM product_variants").fetchone()[0]

    # 4. 🚨 Low Stock Alerts volume count (items <= 5 units)
    low_stock_alerts = conn.execute("SELECT COUNT(*) FROM product_variants WHERE stock_qty <= 5").fetchone()[0]

    # 5. 📜 Fetch structural item matrix list for the datatable display
    inventory_items = conn.execute("""
        SELECT p.name, p.base_price, v.id as variant_id, v.size, v.color, v.stock_qty
        FROM products p
        JOIN product_variants v ON p.id = v.product_id
        ORDER BY v.stock_qty ASC
    """).fetchall()

    conn.close()
    
    return render_template(
        'inventory.html',
        inventory_items=inventory_items,
        total_value=total_value,
        total_units=total_units,
        low_stock_alerts=low_stock_alerts
    )

@app.route('/customers', methods=['GET', 'POST'])
@login_required
def customers():
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        try:
            conn.execute("INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        return redirect(url_for('customers'))
        
    # --- 📈 LIVE CUSTOMER LEDGER ANALYTICS GENERATION ---
    # 1. Real Account Metric Counter
    total_customers = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    
    # 2. Real Combined Loyalty Points Summation
    total_points = conn.execute("SELECT COALESCE(SUM(loyalty_balance), 0) FROM customers").fetchone()[0]
    
    # 3. Real Retention Ratio Calculation
    repeat_rate = 0.0
    if total_customers > 0:
        repeat_buyers = conn.execute("""
            SELECT COUNT(*) FROM (
                SELECT customer_id FROM bills 
                WHERE customer_id IS NOT NULL 
                GROUP BY customer_id HAVING COUNT(*) > 1
            )
        """).fetchone()[0]
        repeat_rate = (repeat_buyers / total_customers) * 100

    all_customers = conn.execute("SELECT * FROM customers ORDER BY created_at DESC").fetchall()
    conn.close()
    
    return render_template(
        'customers.html', 
        customers=all_customers, 
        total_customers=total_customers,
        total_points=total_points,
        repeat_rate=round(repeat_rate, 1)
    )

@app.route('/reports')
@login_required
def reports():
    # 📆 Grab date filter parameters from request URL (defaulting to current month range)
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')

    conn = get_db_connection()
    
    # 🟢 FIX: Explicitly append the 'b.' table prefix to tell SQLite to look at the bill's date
    where_clause = "WHERE 1=1"
    params = []
    
    if start_date:
        where_clause += " AND date(b.created_at) >= date(?)"
        params.append(start_date)
    if end_date:
        where_clause += " AND date(b.created_at) <= date(?)"
        params.append(end_date)
    else:
        # Default view logic constraint: if no date is picked, show current month sales automatically
        if not start_date:
            where_clause += " AND strftime('%m', b.created_at) = strftime('%m', 'now') AND strftime('%Y', b.created_at) = strftime('%Y', 'now')"

    # 1. 📊 Calculate Cumulative Operational Totals Matrices (Explicitly query from bills)
    metrics = conn.execute(f"""
        SELECT 
            COALESCE(SUM(b.grand_total), 0) as gross_revenue,
            COALESCE(SUM(b.subtotal), 0) as net_subtotal,
            COALESCE(SUM(b.gst_amount), 0) as total_gst,
            COALESCE(SUM(b.discount), 0) as total_discount,
            COUNT(b.id) as total_bills,
            COALESCE(AVG(b.grand_total), 0) as avg_bill_value
        FROM bills b
        {where_clause}
    """, params).fetchone()

    # 2. 💳 Breakdown Matrix By Mode of Transaction Allocation
    payment_breakdown = conn.execute(f"""
        SELECT b.payment_mode, COALESCE(SUM(b.grand_total), 0) as mode_total, COUNT(b.id) as volume
        FROM bills b
        {where_clause}
        GROUP BY b.payment_mode
    """, params).fetchall()

    # 3. 📜 Fetch Complete Historical Bills Statement Log
    bills_log = conn.execute(f"""
        SELECT b.bill_number, b.created_at, b.grand_total, b.payment_mode, b.gst_amount,
               COALESCE(c.name, 'Walking Customer') as customer_name
        FROM bills b
        LEFT JOIN customers c ON b.customer_id = c.id
        {where_clause}
        ORDER BY b.created_at DESC
    """, params).fetchall()

    conn.close()

    return render_template(
        'reports.html',
        start_date=start_date,
        end_date=end_date,
        gross_revenue=metrics['gross_revenue'],
        total_gst=metrics['total_gst'],
        total_discount=metrics['total_discount'],
        total_bills=metrics['total_bills'],
        avg_bill_value=metrics['avg_bill_value'],
        payment_breakdown=payment_breakdown,
        bills_log=bills_log
    )

# --- ⚙️ SETTINGS ENDPOINTS ---

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    conn = get_db_connection()
    
    if request.method == 'POST':
        # 1. Update Core Metadata Store Config Profile parameters
        store_name = request.form.get('store_name')
        store_address = request.form.get('store_address')
        store_phone = request.form.get('store_phone')
        footer_thanks = request.form.get('receipt_footer_thanks')
        footer_policy = request.form.get('receipt_footer_policy')
        
        conn.execute("""
            UPDATE system_settings 
            SET store_name = ?, store_address = ?, store_phone = ?, 
                receipt_footer_thanks = ?, receipt_footer_policy = ?
            WHERE id = 1
        """, (store_name, store_address, store_phone, footer_thanks, footer_policy,))
        conn.commit()
        flash("Store master metadata configurations updated successfully.", "success")
        conn.close()
        return redirect(url_for('settings'))

    config = conn.execute("SELECT * FROM system_settings WHERE id = 1").fetchone()
    conn.close()
    return render_template('settings.html', config=config)

@app.route('/settings/security', methods=['POST'])
@login_required
def update_security():
    # 2. Update Authentication Keys Pipeline
    current_pw = request.form.get('current_password')
    new_pw = request.form.get('new_password')
    
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    
    if user and check_password_hash(user['password_hash'], current_pw):
        hashed_pw = generate_password_hash(new_pw)
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hashed_pw, session['user_id']))
        conn.commit()
        flash("Profile password updated securely.", "success")
    else:
        flash("Operational Verification Failed: Current password entry is inaccurate.", "danger")
        
    conn.close()
    return redirect(url_for('settings'))

@app.route('/settings/backup')
@login_required
def backup_database():
    # 3. Export data security mirror file download pipeline
    try:
        return send_file(app.config['DATABASE_FILE'], as_attachment=True, download_name='nk_fashion_backup.db')
    except Exception as e:
        flash(f"Backup operation failure: {str(e)}", "danger")
        return redirect(url_for('settings'))

# --- API Endpoints ---
@app.route('/api/products/search', methods=['GET'])
@login_required
def search_products():
    term = request.args.get('q', '')
    conn = get_db_connection()
    results = conn.execute("""
        SELECT p.id, p.name, p.base_price, p.gst_percent, v.id as variant_id, v.size, v.color, v.stock_qty
        FROM products p
        JOIN product_variants v ON p.id = v.product_id
        WHERE p.name LIKE ? OR p.barcode = ?
    """, (f'%{term}%', term)).fetchall()
    conn.close()
    return jsonify([dict(row) for row in results])

@app.route('/api/billing/checkout', methods=['POST'])
@login_required
def checkout():
    data = request.json
    cart_items = data.get('cart', [])
    customer_phone = data.get('phone', '')
    payment_mode = data.get('payment_mode', 'Cash')
    
    if not cart_items:
        return jsonify({"success": False, "message": "Cart empty"}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        customer = conn.execute("SELECT id FROM customers WHERE phone = ?", (customer_phone,)).fetchone()
        customer_id = customer['id'] if customer else None
        
        subtotal = sum(float(item['basePrice']) * int(item['quantity']) for item in cart_items)
        total_gst = sum((float(item['basePrice']) * int(item['quantity'])) * (float(item['gstPercent']) / 100) for item in cart_items)
        discount = float(data.get('discount', 0))
        grand_total = (subtotal + total_gst) - discount
        
        bill_number = f"NKF-2026-{cursor.execute('SELECT COUNT(*) FROM bills').fetchone()[0] + 1001}"
        
        cursor.execute("""
            INSERT INTO bills (bill_number, customer_id, user_id, subtotal, discount, gst_amount, grand_total, payment_mode)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (bill_number, customer_id, session.get('user_id'), subtotal, discount, total_gst, grand_total, payment_mode))
        bill_id = cursor.lastrowid
        
        for item in cart_items:
            cursor.execute("""
                INSERT INTO bill_items (bill_id, product_id, variant_id, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (bill_id, item['id'], item['variant_id'], item['quantity'], item['basePrice'], item['quantity'] * item['basePrice']))
            
            cursor.execute("UPDATE product_variants SET stock_qty = stock_qty - ? WHERE id = ?", (item['quantity'], item['variant_id']))
            
        conn.commit()
        return jsonify({"success": True, "bill_number": bill_number, "grand_total": grand_total})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)