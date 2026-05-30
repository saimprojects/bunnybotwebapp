import os
import psycopg2
from urllib.parse import urlparse

def get_db_connection():
    """Get database connection"""
    url = os.environ.get('DATABASE_URL')
    if not url:
        raise ValueError("DATABASE_URL environment variable is not set")
    
    try:
        # Parse the URL
        result = urlparse(url)
        
        # Check if it's PostgreSQL
        if 'postgres' in result.scheme:
            conn = psycopg2.connect(url, sslmode='require')
        else:
            conn = psycopg2.connect(url)
        
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        raise

def get_user(user_id):
    """Get user by ID"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user

def get_products():
    """Get all active products"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products WHERE is_active = TRUE AND stock > 0 ORDER BY id")
    products = cur.fetchall()
    cur.close()
    conn.close()
    return products

def get_product(product_id):
    """Get product by ID"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cur.fetchone()
    cur.close()
    conn.close()
    return product