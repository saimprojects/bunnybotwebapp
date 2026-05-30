from flask import Flask, render_template, request, jsonify
import os
import sys

# Add parent directory to path to import shared database module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bot.database import get_db_connection, get_user, get_products, get_product

app = Flask(__name__)

@app.route('/')
def index():
    user_id = request.args.get('user_id')
    user = None
    if user_id:
        user = get_user(user_id)
    return render_template('index.html', user=user)

@app.route('/products')
def products_list():
    products = get_products()
    return render_template('products.html', products=products)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = get_product(product_id)
    return render_template('product_detail.html', product=product)

@app.route('/wallet')
def wallet():
    user_id = request.args.get('user_id')
    user = get_user(user_id) if user_id else None
    
    # Get transactions
    transactions = []
    if user_id:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM transactions WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
        transactions = cur.fetchall()
        cur.close()
        conn.close()
        
    return render_template('wallet.html', user=user, transactions=transactions)

@app.route('/profile')
def profile():
    user_id = request.args.get('user_id')
    user = get_user(user_id) if user_id else None
    return render_template('profile.html', user=user)

@app.route('/history')
def history():
    user_id = request.args.get('user_id')
    orders = []
    if user_id:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT o.*, p.name as product_name 
            FROM orders o 
            JOIN products p ON o.product_id = p.id 
            WHERE o.user_id = %s 
            ORDER BY o.created_at DESC
        """, (user_id,))
        orders = cur.fetchall()
        cur.close()
        conn.close()
    return render_template('history.html', orders=orders)

@app.route('/support')
def support():
    return render_template('support.html')

# API Endpoints
@app.route('/api/products')
def api_products():
    return jsonify(get_products())

@app.route('/api/user/<int:user_id>')
def api_user(user_id):
    return jsonify(get_user(user_id))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
