from flask import Flask, render_template, request, redirect, url_for, flash, session, g
import sqlite3

app = Flask(__name__)
app.secret_key = "shabu_secret"
DATABASE = 'shabu_shop.db'

TRANSLATIONS = {
    'en': {
        'title': '🍲 Shabu Shop Admin',
        'dashboard': 'Dashboard',
        'manage_menu': 'Manage Menu',
        'tables': 'Tables',
        'total_orders': 'Total Orders',
        'total_revenue': 'Total Revenue',
        'active_tables': 'Active Tables',
        'recent_orders': 'Recent Orders',
        'id': 'ID',
        'table': 'Table',
        'time': 'Time',
        'total': 'Total',
        'status': 'Status',
        'menu_mgmt': 'Menu Management',
        'add_item': 'Add Menu Item',
        'name': 'Name',
        'category': 'Category',
        'price': 'Price',
        'actions': 'Actions',
        'edit': 'Edit',
        'delete': 'Delete',
        'save': 'Save Changes',
        'close': 'Close',
        'tables_status': 'Tables Management',
        'capacity': 'Capacity',
        'available': 'Available',
        'occupied': 'Occupied',
        'reserved': 'Reserved',
        'edit_item': 'Edit Item',
        'add_new_item': 'Add New Item',
        'confirm_delete': 'Are you sure you want to delete this?',
        'add_table': 'Add Table',
        'edit_table': 'Edit Table',
        'table_number': 'Table Number'
    },
    'th': {
        'title': '🍲 ชาบูตี๋ใหญ่',
        'dashboard': 'หน้าหลัก',
        'manage_menu': 'จัดการเมนู',
        'tables': 'สถานะโต๊ะ',
        'total_orders': 'ออเดอร์ทั้งหมด',
        'total_revenue': 'รายได้รวม (บาท)',
        'active_tables': 'โต๊ะที่มีลูกค้า',
        'recent_orders': 'ออเดอร์ล่าสุด',
        'id': 'รหัส',
        'table': 'โต๊ะ',
        'time': 'เวลา',
        'total': 'ยอดรวม',
        'status': 'สถานะ',
        'menu_mgmt': 'จัดการรายการอาหาร',
        'add_item': 'เพิ่มเมนูใหม่',
        'name': 'ชื่อเมนู',
        'category': 'หมวดหมู่',
        'price': 'ราคา',
        'actions': 'จัดการ',
        'edit': 'แก้ไข',
        'delete': 'ลบ',
        'save': 'บันทึกข้อมูล',
        'close': 'ปิด',
        'tables_status': 'จัดการโต๊ะและสถานะ',
        'capacity': 'ความจุ (ที่นั่ง)',
        'available': 'ว่าง',
        'occupied': 'ไม่ว่าง',
        'reserved': 'จองแล้ว',
        'edit_item': 'แก้ไขรายการ',
        'add_new_item': 'เพิ่มรายการใหม่',
        'confirm_delete': 'คุณแน่ใจหรือไม่ว่าต้องการลบรายการนี้?',
        'add_table': 'เพิ่มโต๊ะใหม่',
        'edit_table': 'แก้ไขโต๊ะ',
        'table_number': 'หมายเลขโต๊ะ'
    }
}

@app.before_request
def before_request():
    g.lang = session.get('lang', 'th')
    g.t = TRANSLATIONS[g.lang]

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/set_lang/<lang>')
def set_lang(lang):
    if lang in ['en', 'th']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('index'))

@app.route('/')
def index():
    conn = get_db_connection()
    total_orders = conn.execute('SELECT COUNT(*) FROM Orders').fetchone()[0]
    total_revenue = conn.execute('SELECT SUM(total_price) FROM Orders WHERE status = "Completed"').fetchone()[0]
    active_tables = conn.execute('SELECT COUNT(*) FROM Tables WHERE status = "Occupied"').fetchone()[0]
    
    recent_orders = conn.execute('''
        SELECT o.order_id, t.table_number, o.order_time, o.total_price, o.status
        FROM Orders o
        JOIN Tables t ON o.table_id = t.table_id
        ORDER BY o.order_time DESC
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    return render_template('index.html', 
                           total_orders=total_orders, 
                           total_revenue=total_revenue, 
                           active_tables=active_tables,
                           recent_orders=recent_orders)

@app.route('/menu')
def menu():
    conn = get_db_connection()
    items = conn.execute('''
        SELECT m.item_id, m.name, m.price, c.category_name, m.category_id
        FROM MenuItems m
        JOIN MenuCategories c ON m.category_id = c.category_id
    ''').fetchall()
    categories = conn.execute('SELECT * FROM MenuCategories').fetchall()
    conn.close()
    return render_template('menu.html', items=items, categories=categories)

@app.route('/menu/add', methods=['POST'])
def add_menu_item():
    name = request.form['name']
    price = request.form['price']
    category_id = request.form['category_id']
    
    conn = get_db_connection()
    conn.execute('INSERT INTO MenuItems (name, price, category_id) VALUES (?, ?, ?)',
                 (name, price, category_id))
    conn.commit()
    conn.close()
    flash('เพิ่มเมนูสำเร็จ!' if g.lang == 'th' else 'Menu item added successfully!', 'success')
    return redirect(url_for('menu'))

@app.route('/menu/edit/<int:item_id>', methods=['POST'])
def edit_menu_item(item_id):
    name = request.form['name']
    price = request.form['price']
    category_id = request.form['category_id']
    
    conn = get_db_connection()
    conn.execute('UPDATE MenuItems SET name = ?, price = ?, category_id = ? WHERE item_id = ?',
                 (name, price, category_id, item_id))
    conn.commit()
    conn.close()
    flash('อัพเดทเมนูสำเร็จ!' if g.lang == 'th' else 'Menu item updated successfully!', 'success')
    return redirect(url_for('menu'))

@app.route('/menu/delete/<int:item_id>')
def delete_menu_item(item_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM MenuItems WHERE item_id = ?', (item_id,))
    conn.commit()
    conn.close()
    flash('ลบเมนูสำเร็จ!' if g.lang == 'th' else 'Menu item deleted successfully!', 'danger')
    return redirect(url_for('menu'))

@app.route('/tables')
def tables():
    conn = get_db_connection()
    tables = conn.execute('SELECT * FROM Tables').fetchall()
    conn.close()
    return render_template('tables.html', tables=tables)

@app.route('/tables/add', methods=['POST'])
def add_table():
    table_number = request.form['table_number']
    capacity = request.form['capacity']
    status = request.form.get('status', 'Available')
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Tables (table_number, capacity, status) VALUES (?, ?, ?)',
                     (table_number, capacity, status))
        conn.commit()
        flash('เพิ่มโต๊ะสำเร็จ!' if g.lang == 'th' else 'Table added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('หมายเลขโต๊ะนี้มีอยู่แล้ว' if g.lang == 'th' else 'Table number already exists!', 'danger')
    finally:
        conn.close()
    return redirect(url_for('tables'))

@app.route('/tables/edit/<int:table_id>', methods=['POST'])
def edit_table(table_id):
    table_number = request.form['table_number']
    capacity = request.form['capacity']
    status = request.form['status']
    
    conn = get_db_connection()
    try:
        conn.execute('UPDATE Tables SET table_number = ?, capacity = ?, status = ? WHERE table_id = ?',
                     (table_number, capacity, status, table_id))
        conn.commit()
        flash('อัพเดทโต๊ะสำเร็จ!' if g.lang == 'th' else 'Table updated successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('หมายเลขโต๊ะนี้มีอยู่แล้ว' if g.lang == 'th' else 'Table number already exists!', 'danger')
    finally:
        conn.close()
    return redirect(url_for('tables'))

@app.route('/tables/delete/<int:table_id>')
def delete_table(table_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Tables WHERE table_id = ?', (table_id,))
    conn.commit()
    conn.close()
    flash('ลบโต๊ะสำเร็จ!' if g.lang == 'th' else 'Table deleted successfully!', 'danger')
    return redirect(url_for('tables'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)