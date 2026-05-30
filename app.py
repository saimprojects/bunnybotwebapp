from flask import Flask, render_template, request, jsonify
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import from local files - NO 'bot.' prefix
from database import get_db_connection, get_user, get_products, get_product

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'bunny-tools-secret-key-2026')

@app.route('/')
def index():
    user_id = request.args.get('user_id')
    user = None
    if user_id and user_id.isdigit():
        try:
            user = get_user(int(user_id))
        except Exception as e:
            print(f"Error fetching user: {e}")
    return render_template('index.html', user=user)

@app.route('/products')
def products_list():
    try:
        products = get_products()
        return render_template('products.html', products=products)
    except Exception as e:
        print(f"Error fetching products: {e}")
        return render_template('products.html', products=[])

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    try:
        product = get_product(product_id)
        return render_template('product_detail.html', product=product)
    except Exception as e:
        print(f"Error fetching product: {e}")
        return render_template('product_detail.html', product=None)

@app.route('/wallet')
def wallet():
    user_id = request.args.get('user_id')
    user = None
    transactions = []
    
    if user_id and user_id.isdigit():
        try:
            user_id_int = int(user_id)
            user = get_user(user_id_int)
            
            # Get transactions
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT * FROM transactions WHERE user_id = %s ORDER BY created_at DESC", (user_id_int,))
            transactions = cur.fetchall()
            cur.close()
            conn.close()
        except Exception as e:
            print(f"Error fetching wallet data: {e}")
        
    return render_template('wallet.html', user=user, transactions=transactions)

@app.route('/profile')
def profile():
    user_id = request.args.get('user_id')
    user = None
    
    if user_id and user_id.isdigit():
        try:
            user = get_user(int(user_id))
        except Exception as e:
            print(f"Error fetching profile: {e}")
            
    return render_template('profile.html', user=user)

@app.route('/history')
def history():
    user_id = request.args.get('user_id')
    orders = []
    
    if user_id and user_id.isdigit():
        try:
            user_id_int = int(user_id)
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT o.*, p.name as product_name 
                FROM orders o 
                JOIN products p ON o.product_id = p.id 
                WHERE o.user_id = %s 
                ORDER BY o.created_at DESC
            """, (user_id_int,))
            orders = cur.fetchall()
            cur.close()
            conn.close()
        except Exception as e:
            print(f"Error fetching history: {e}")
            
    return render_template('history.html', orders=orders)

@app.route('/support')
def support():
    return render_template('support.html')

# API Endpoints
@app.route('/api/products')
def api_products():
    try:
        products = get_products()
        # Convert to serializable format
        products_list = []
        for p in products:
            products_list.append({
                'id': p[0],
                'name': p[1],
                'duration': p[2],
                'price': p[3],
                'stock': p[4],
                'description': p[5],
                'features': p[6],
                'warranty': p[7],
                'category': p[8]
            })
        return jsonify({'success': True, 'products': products_list})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/user/<int:user_id>')
def api_user(user_id):
    try:
        user = get_user(user_id)
        if user:
            user_data = {
                'id': user[0],
                'username': user[1],
                'created_at': user[2],
                'balance': user[3],
                'total_orders': user[4],
                'referrals': user[5],
                'referral_earnings': user[6]
            }
            return jsonify({'success': True, 'user': user_data})
        return jsonify({'success': False, 'error': 'User not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/balance/<int:user_id>')
def api_balance(user_id):
    try:
        user = get_user(user_id)
        if user:
            return jsonify({'success': True, 'balance': user[3]})
        return jsonify({'success': False, 'error': 'User not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'bunnybot-webapp'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)