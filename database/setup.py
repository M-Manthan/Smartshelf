from database.connection import get_connection


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # ==========================
    # Categories Table
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT NOT NULL UNIQUE,

        description TEXT,

        is_active INTEGER NOT NULL DEFAULT 1,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Units Table
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS units (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT NOT NULL UNIQUE,

        symbol TEXT NOT NULL UNIQUE,

        description TEXT,

        is_active INTEGER NOT NULL DEFAULT 1,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Products Table
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        sku TEXT UNIQUE,

        barcode TEXT UNIQUE,

        name TEXT NOT NULL,

        category_id INTEGER NOT NULL,

        unit_id INTEGER NOT NULL,

        brand TEXT,

        purchase_price REAL NOT NULL,

        selling_price REAL NOT NULL,

        quantity INTEGER NOT NULL DEFAULT 0,

        min_stock INTEGER DEFAULT 5,

        max_stock INTEGER,

        expiry_date DATE,

        is_active INTEGER NOT NULL DEFAULT 1,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (category_id)
            REFERENCES categories(id),

        FOREIGN KEY (unit_id)
            REFERENCES units(id)

    )
    """)

    # ==========================
    # Users Table (authentication)
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE NOT NULL,

        password_hash TEXT NOT NULL,

        role TEXT NOT NULL DEFAULT 'staff',

        email TEXT,

        phone TEXT,

        last_login TIMESTAMP,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Feedback (shopkeepers -> developer)
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,

        message TEXT NOT NULL,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Password Reset OTPs
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS password_reset_otps (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT NOT NULL,

        otp_hash TEXT NOT NULL,

        expires_at TIMESTAMP NOT NULL,

        used INTEGER NOT NULL DEFAULT 0,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Activity Log (for the admin Monitoring page)
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS activity_log (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,

        action TEXT NOT NULL,

        details TEXT,

        level TEXT NOT NULL DEFAULT 'info',

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Sales Table
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        product_id INTEGER NOT NULL,

        quantity INTEGER NOT NULL,

        unit_price REAL NOT NULL,

        total_amount REAL NOT NULL,

        sale_date TEXT NOT NULL,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (product_id) REFERENCES products(id)

    )
    """)

    # ==========================
    # Settings Table
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (

        key TEXT PRIMARY KEY,

        value TEXT

    )
    """)

    default_settings = {
        "store_name": "My Store",
        "store_contact": "",
        "currency_symbol": "₹",
        "low_stock_threshold": "5"
    }

    for key, value in default_settings.items():
        cursor.execute("""
            INSERT OR IGNORE INTO settings (key, value)
            VALUES (?, ?)
        """, (key, value))

    conn.commit()
    conn.close()

    print("✅ Database Initialized Successfully")


if __name__ == "__main__":
    create_tables()