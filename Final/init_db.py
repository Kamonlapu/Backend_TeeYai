import sqlite3

def init_db():
    conn = sqlite3.connect('shabu_shop.db')
    cursor = conn.cursor()

    cursor.executescript('''
    DROP TABLE IF EXISTS OrderDetails;
    DROP TABLE IF EXISTS Orders;
    DROP TABLE IF EXISTS MenuItems;
    DROP TABLE IF EXISTS MenuCategories;
    DROP TABLE IF EXISTS Tables;

    CREATE TABLE Tables (
        table_id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_number TEXT NOT NULL UNIQUE,
        capacity INTEGER NOT NULL,
        status TEXT DEFAULT 'Available'
    );

    CREATE TABLE MenuCategories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_name TEXT NOT NULL UNIQUE
    );

    CREATE TABLE MenuItems (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        category_id INTEGER,
        FOREIGN KEY (category_id) REFERENCES MenuCategories (category_id)
    );

    CREATE TABLE Orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_id INTEGER,
        order_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        total_price REAL DEFAULT 0,
        status TEXT DEFAULT 'Pending',
        FOREIGN KEY (table_id) REFERENCES Tables (table_id)
    );

    CREATE TABLE OrderDetails (
        detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        item_id INTEGER,
        quantity INTEGER NOT NULL,
        subtotal REAL NOT NULL,
        FOREIGN KEY (order_id) REFERENCES Orders (order_id),
        FOREIGN KEY (item_id) REFERENCES MenuItems (item_id)
    );
    ''')

    tables = [('T01', 2), ('T02', 2), ('T03', 4), ('T04', 4), ('T05', 4), 
              ('T06', 6), ('T07', 6), ('T08', 8), ('T09', 2), ('T10', 4)]
    cursor.executemany('INSERT INTO Tables (table_number, capacity) VALUES (?, ?)', tables)

    categories = [('Meat',), ('Vegetables',), ('Seafood',), ('Soup',), ('Drinks',)]
    cursor.executemany('INSERT INTO MenuCategories (category_name) VALUES (?)', categories)

    menu_items = [
        ('Wagyu Beef', 250, 1), ('Pork Belly', 120, 1), ('Chicken Breast', 80, 1),
        ('Chinese Cabbage', 30, 2), ('Morning Glory', 25, 2), ('Enoki Mushroom', 35, 2),
        ('Shrimp', 150, 3), ('Squid', 130, 3), ('Salmon', 180, 3), ('Mussels', 110, 3),
        ('Miso Soup', 0, 4), ('Tom Yum Soup', 50, 4),
        ('Oolong Tea', 20, 5), ('Coke', 25, 5), ('Drinking Water', 10, 5)
    ]
    cursor.executemany('INSERT INTO MenuItems (name, price, category_id) VALUES (?, ?, ?)', menu_items)

    orders = [
        (1, 450, 'Completed'), (2, 300, 'Completed'), (3, 1000, 'Completed'),
        (4, 250, 'Pending'), (5, 500, 'Completed'), (6, 150, 'Pending'),
        (7, 800, 'Completed'), (8, 350, 'Completed'), (9, 200, 'Pending'), (10, 600, 'Completed')
    ]
    cursor.executemany('INSERT INTO Orders (table_id, total_price, status) VALUES (?, ?, ?)', orders)

    order_details = [
        (1, 1, 1, 250), (1, 14, 2, 50), (2, 2, 2, 240), (3, 1, 3, 750),
        (3, 13, 1, 20), (4, 1, 1, 250), (5, 7, 2, 300), (6, 9, 1, 0),
        (7, 1, 2, 500), (8, 2, 2, 240), (10, 3, 2, 160), (10, 15, 2, 20),
        (1, 4, 1, 30), (2, 5, 2, 50), (3, 11, 1, 0), (4, 6, 2, 70),
        (5, 8, 1, 130), (6, 12, 1, 50), (7, 10, 1, 110), (8, 13, 2, 40)
    ]
    cursor.executemany('INSERT INTO OrderDetails (order_id, item_id, quantity, subtotal) VALUES (?, ?, ?, ?)', order_details)

    conn.commit()
    conn.close()
    print("Database initialized with mock data.")

if __name__ == '__main__':
    init_db()
