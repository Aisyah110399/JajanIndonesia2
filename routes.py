import logging
from flask import render_template, redirect, url_for, flash, request, jsonify, session, abort
from flask_login import login_user, logout_user, login_required, current_user
from urllib.parse import urlparse
from sqlalchemy import func

from app import app, db
from models import User, Product, Category, Rating, Order, OrderItem, CartItem
from recommendation import get_recommendations
from utils import admin_required


# Home route
@app.route('/')
def index():
    categories = Category.query.all()
    featured_products = Product.query.order_by(func.random()).limit(4).all()
    
    # Get recommendations if user is logged in
    recommended_products = []
    if current_user.is_authenticated:
        recommended_products = get_recommendations(current_user.id)
    
    return render_template('index.html', 
                          categories=categories,
                          featured_products=featured_products,
                          recommended_products=recommended_products)

# Authentication routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = 'remember' in request.form
        
        user = User.query.filter_by(username=username).first()
        
        if user is None or not user.check_password(password):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login'))
            
        login_user(user, remember=remember)
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('index')
            
        return redirect(next_page)
        
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('register'))
            
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
            
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
            
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

# Category routes
@app.route('/category/<category_name>')
def category(category_name):
    category = Category.query.filter_by(name=category_name).first_or_404()
    products = Product.query.filter_by(category_id=category.id).all()
    return render_template('products.html', category=category, products=products)

@app.route('/categories')
def categories():
    all_categories = Category.query.all()
    return render_template('categories.html', categories=all_categories)

# Product routes
@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    user_rating = None
    if current_user.is_authenticated:
        user_rating = Rating.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    # Get similar products
    similar_products = Product.query.filter_by(category_id=product.category_id).filter(Product.id != product_id).limit(4).all()
    
    return render_template('product_detail.html', 
                          product=product, 
                          user_rating=user_rating,
                          similar_products=similar_products)

@app.route('/products')
def products():
    search_query = request.args.get('search', '')
    category_id = request.args.get('category', '')
    
    query = Product.query
    
    if search_query:
        query = query.filter(Product.name.ilike(f'%{search_query}%'))
    
    if category_id and category_id.isdigit():
        query = query.filter_by(category_id=int(category_id))
    
    products = query.all()
    categories = Category.query.all()
    
    return render_template('products.html', 
                          products=products,
                          categories=categories,
                          search_query=search_query,
                          category_id=category_id)

# Rating routes
@app.route('/rate/<int:product_id>', methods=['POST'])
@login_required
def rate_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    rating_value = int(request.form.get('rating'))
    review = request.form.get('review', '')
    
    if not 1 <= rating_value <= 5:
        flash('Rating must be between 1 and 5', 'danger')
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Check if user already rated this product
    existing_rating = Rating.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if existing_rating:
        existing_rating.rating = rating_value
        existing_rating.review = review
        db.session.commit()
        flash('Your rating has been updated', 'success')
    else:
        new_rating = Rating(user_id=current_user.id, product_id=product_id, 
                           rating=rating_value, review=review)
        db.session.add(new_rating)
        db.session.commit()
        flash('Your rating has been submitted', 'success')
    
    return redirect(url_for('product_detail', product_id=product_id))

# Cart routes
@app.route('/cart')
@login_required
def cart():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get('quantity', 1))
    
    if quantity < 1:
        flash('Quantity must be at least 1', 'danger')
        return redirect(url_for('product_detail', product_id=product_id))
    
    if product.stock < quantity:
        flash(f'Sorry, only {product.stock} items available in stock', 'danger')
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Check if product already in cart
    cart_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(user_id=current_user.id, product_id=product_id, quantity=quantity)
        db.session.add(cart_item)
    
    db.session.commit()
    flash('Product added to cart', 'success')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'cart_count': get_cart_count()})
    
    return redirect(url_for('cart'))

@app.route('/update_cart/<int:cart_item_id>', methods=['POST'])
@login_required
def update_cart(cart_item_id):
    cart_item = CartItem.query.get_or_404(cart_item_id)
    
    # Ensure the cart item belongs to the current user
    if cart_item.user_id != current_user.id:
        abort(403)
    
    quantity = int(request.form.get('quantity', 1))
    
    if quantity < 1:
        db.session.delete(cart_item)
    else:
        if quantity > cart_item.product.stock:
            quantity = cart_item.product.stock
            flash(f'Quantity adjusted to available stock ({quantity})', 'warning')
        
        cart_item.quantity = quantity
    
    db.session.commit()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        total = sum(item.product.price * item.quantity for item in cart_items)
        return jsonify({
            'success': True, 
            'item_total': cart_item.product.price * cart_item.quantity if quantity >= 1 else 0,
            'cart_total': total,
            'cart_count': get_cart_count()
        })
    
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:cart_item_id>', methods=['POST'])
@login_required
def remove_from_cart(cart_item_id):
    cart_item = CartItem.query.get_or_404(cart_item_id)
    
    # Ensure the cart item belongs to the current user
    if cart_item.user_id != current_user.id:
        abort(403)
    
    db.session.delete(cart_item)
    db.session.commit()
    
    flash('Item removed from cart', 'success')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        total = sum(item.product.price * item.quantity for item in cart_items)
        return jsonify({
            'success': True, 
            'cart_total': total,
            'cart_count': get_cart_count()
        })
    
    return redirect(url_for('cart'))

# Helper function to get cart count
def get_cart_count():
    if current_user.is_authenticated:
        return CartItem.query.filter_by(user_id=current_user.id).count()
    return 0

# Make cart count available in all templates
@app.context_processor
def inject_cart_count():
    return {'cart_count': get_cart_count()}

# Checkout routes
@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('Your cart is empty', 'info')
        return redirect(url_for('cart'))
    
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    if request.method == 'POST':
        shipping_address = request.form.get('shipping_address')
        payment_method = request.form.get('payment_method')
        
        if not shipping_address or not payment_method:
            flash('Please fill out all fields', 'danger')
            return redirect(url_for('checkout'))
        
        # Create order
        order = Order(
            user_id=current_user.id,
            total_amount=total,
            shipping_address=shipping_address,
            payment_method=payment_method
        )
        db.session.add(order)
        db.session.flush()  # To get the order ID
        
        # Create order items
        for cart_item in cart_items:
            # Check if product is still in stock
            if cart_item.product.stock < cart_item.quantity:
                db.session.rollback()
                flash(f'Sorry, {cart_item.product.name} has only {cart_item.product.stock} items in stock', 'danger')
                return redirect(url_for('cart'))
            
            # Create order item
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
            db.session.add(order_item)
            
            # Update product stock
            cart_item.product.stock -= cart_item.quantity
            
            # Remove cart item
            db.session.delete(cart_item)
        
        db.session.commit()
        
        flash('Order placed successfully!', 'success')
        return redirect(url_for('order_confirmation', order_id=order.id))
    
    return render_template('checkout.html', cart_items=cart_items, total=total)

@app.route('/order/confirmation/<int:order_id>')
@login_required
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Ensure the order belongs to the current user
    if order.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    
    return render_template('checkout.html', order=order, confirmation=True)

# User profile routes
@app.route('/profile')
@login_required
def profile():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.order_date.desc()).all()
    return render_template('profile.html', orders=orders)

# Admin routes
@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    total_users = User.query.count()
    total_products = Product.query.count()
    total_orders = Order.query.count()
    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(5).all()
    
    # Calculate total sales
    total_sales = db.session.query(func.sum(Order.total_amount)).scalar() or 0
    
    return render_template('admin/dashboard.html', 
                          total_users=total_users,
                          total_products=total_products,
                          total_orders=total_orders,
                          total_sales=total_sales,
                          recent_orders=recent_orders)

@app.route('/admin/products', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_products():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = request.form.get('price')
        stock = request.form.get('stock')
        category_id = request.form.get('category_id')
        image_url = request.form.get('image_url')
        
        if not all([name, price, stock, category_id]):
            flash('Please fill out all required fields', 'danger')
            return redirect(url_for('admin_products'))
        
        product = Product(
            name=name,
            description=description,
            price=float(price),
            stock=int(stock),
            category_id=int(category_id),
            image_url=image_url
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product added successfully', 'success')
        return redirect(url_for('admin_products'))
    
    products = Product.query.all()
    categories = Category.query.all()
    return render_template('admin/products.html', products=products, categories=categories)

@app.route('/admin/product/<int:product_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price'))
        product.stock = int(request.form.get('stock'))
        product.category_id = int(request.form.get('category_id'))
        product.image_url = request.form.get('image_url')
        
        db.session.commit()
        
        flash('Product updated successfully', 'success')
        return redirect(url_for('admin_products'))
    
    categories = Category.query.all()
    return render_template('admin/products.html', product=product, categories=categories, edit=True)

@app.route('/admin/product/delete/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    # Cek apakah produk masih ada di keranjang pengguna
    cart_items_count = CartItem.query.filter_by(product_id=product_id).count()
    if cart_items_count > 0:
        flash('Produk tidak bisa dihapus karena masih ada di keranjang pengguna.', 'danger')
        return redirect(url_for('admin_products'))
    
    # Jika aman, hapus produk
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully', 'success')
    return redirect(url_for('admin_products'))

@app.route('/admin/categories', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_categories():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description', '')
        
        if not name:
            flash('Category name is required', 'danger')
            return redirect(url_for('admin_categories'))
        
        if Category.query.filter_by(name=name).first():
            flash('Category already exists', 'danger')
            return redirect(url_for('admin_categories'))
        
        category = Category(name=name, description=description)
        db.session.add(category)
        db.session.commit()
        
        flash('Category added successfully', 'success')
        return redirect(url_for('admin_categories'))
    
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@app.route('/admin/category/<int:category_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description', '')
        
        if not name:
            flash('Category name is required', 'danger')
            return redirect(url_for('admin_edit_category', category_id=category_id))
        
        existing = Category.query.filter_by(name=name).first()
        if existing and existing.id != category_id:
            flash('Category name already exists', 'danger')
            return redirect(url_for('admin_edit_category', category_id=category_id))
        
        category.name = name
        category.description = description
        db.session.commit()
        
        flash('Category updated successfully', 'success')
        return redirect(url_for('admin_categories'))
    
    return render_template('admin/categories.html', category=category, edit=True)

@app.route('/admin/category/delete/<int:category_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    
    # Check if there are products in this category
    if Product.query.filter_by(category_id=category_id).first():
        flash('Cannot delete category with products', 'danger')
        return redirect(url_for('admin_categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('Category deleted successfully', 'success')
    return redirect(url_for('admin_categories'))

@app.route('/admin/orders')
@login_required
@admin_required
def admin_orders():
    status = request.args.get('status', '')
    
    query = Order.query
    
    if status:
        query = query.filter_by(status=status)
    
    orders = query.order_by(Order.order_date.desc()).all()
    
    return render_template('admin/orders.html', orders=orders, current_status=status)

@app.route('/admin/order/<int:order_id>')
@login_required
@admin_required
def admin_order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('admin/order_detail.html', order=order)

@app.route('/admin/order/update_status/<int:order_id>', methods=['POST'])
@login_required
@admin_required
def admin_update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    status = request.form.get('status')
    
    if status not in ['pending', 'completed', 'cancelled']:
        flash('Invalid status', 'danger')
        return redirect(url_for('admin_order_detail', order_id=order_id))
    
    order.status = status
    db.session.commit()
    
    flash('Order status updated', 'success')
    return redirect(url_for('admin_order_detail', order_id=order_id))

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500
