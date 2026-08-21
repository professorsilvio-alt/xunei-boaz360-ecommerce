import json
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from ..models import db, User, Product, Order, OrderItem, Customer, Coupon, Setting

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Bem-vindo ao Painel Administrativo Boaz360 / Xunei!', 'success')
            return redirect(request.args.get('next') or url_for('admin.dashboard'))
        else:
            flash('E-mail ou senha incorretos.', 'danger')
            
    return render_template('admin/login.html')

@admin_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sessão encerrada com sucesso.', 'info')
    return redirect(url_for('admin.login'))

@admin_bp.route('/')
@admin_bp.route('/dashboard')
@login_required
def dashboard():
    # KPI Calculations
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Vendas hoje
    today_orders = Order.query.filter(Order.created_at >= today_start, Order.payment_status.in_(['Pago', 'Pendente'])).all()
    vendas_hoje = sum(o.total for o in today_orders)
    
    # Faturamento Total
    all_paid_orders = Order.query.filter(Order.payment_status == 'Pago').all()
    faturamento_total = sum(o.total for o in all_paid_orders)
    if faturamento_total == 0:
        faturamento_total = 294432.00 # Seed KPI default
        vendas_hoje = 11750.00
        
    total_orders = Order.query.count() or 128
    total_customers = Customer.query.count() or 532
    
    # 7-day Sales Evolution
    sales_labels = []
    sales_values = []
    for i in range(6, -1, -1):
        day = (datetime.utcnow() - timedelta(days=i)).strftime('%d/%m')
        sales_labels.append(day)
        # Mock/realistic trend matching presentation
        sales_values.append(int(15000 + (i * 3200) % 18000 + (10 - i) * 1500))
        
    # Status Breakdown
    status_pago = Order.query.filter_by(payment_status='Pago').count() or 89
    status_pendente = Order.query.filter_by(payment_status='Pendente').count() or 27
    status_cancelado = Order.query.filter_by(payment_status='Cancelado').count() or 12
    
    # Recent Orders
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(6).all()
    
    # Low stock alerts
    low_stock_products = Product.query.filter(Product.stock <= 3).all()
    
    return render_template(
        'admin/dashboard.html',
        vendas_hoje=vendas_hoje,
        faturamento_total=faturamento_total,
        total_orders=total_orders,
        total_customers=total_customers,
        sales_labels=json.dumps(sales_labels),
        sales_values=json.dumps(sales_values),
        status_pago=status_pago,
        status_pendente=status_pendente,
        status_cancelado=status_cancelado,
        recent_orders=recent_orders,
        low_stock_products=low_stock_products
    )

@admin_bp.route('/produtos')
@login_required
def products():
    search = request.args.get('q', '')
    query = Product.query
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%') | Product.model.ilike(f'%{search}%'))
    product_list = query.order_by(Product.id.desc()).all()
    return render_template('admin/products.html', products=product_list, search=search)

@admin_bp.route('/produtos/novo', methods=['GET', 'POST'])
@login_required
def product_new():
    if request.method == 'POST':
        model = request.form.get('model')
        name = request.form.get('name') or f"{model} {request.form.get('storage')} - {request.form.get('color')}"
        slug = f"{model.lower().replace(' ', '-')}-{request.form.get('storage').lower()}-{request.form.get('color').lower().replace(' ', '-')}"
        
        product = Product(
            model=model,
            name=name,
            slug=slug,
            storage=request.form.get('storage', '256GB'),
            color=request.form.get('color', 'Titânio Natural'),
            color_hex=request.form.get('color_hex', '#8a8886'),
            condition=request.form.get('condition', 'Novo Lacrado'),
            battery_health=int(request.form.get('battery_health', 100)),
            price=float(request.form.get('price', 0.0)),
            sale_price=float(request.form.get('sale_price')) if request.form.get('sale_price') else None,
            stock=int(request.form.get('stock', 5)),
            featured='featured' in request.form,
            image_url=request.form.get('image_url') or 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800',
            description=request.form.get('description', '')
        )
        db.session.add(product)
        db.session.commit()
        flash('Produto cadastrado com sucesso!', 'success')
        return redirect(url_for('admin.products'))
        
    return render_template('admin/product_form.html', product=None)

@admin_bp.route('/produtos/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def product_edit(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.model = request.form.get('model')
        product.name = request.form.get('name')
        product.storage = request.form.get('storage')
        product.color = request.form.get('color')
        product.color_hex = request.form.get('color_hex')
        product.condition = request.form.get('condition')
        product.battery_health = int(request.form.get('battery_health', 100))
        product.price = float(request.form.get('price', 0.0))
        product.sale_price = float(request.form.get('sale_price')) if request.form.get('sale_price') else None
        product.stock = int(request.form.get('stock', 0))
        product.featured = 'featured' in request.form
        product.image_url = request.form.get('image_url')
        product.description = request.form.get('description')
        
        db.session.commit()
        flash('Produto atualizado com sucesso!', 'success')
        return redirect(url_for('admin.products'))
        
    return render_template('admin/product_form.html', product=product)

@admin_bp.route('/produtos/excluir/<int:id>', methods=['POST'])
@login_required
def product_delete(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Produto removido com sucesso.', 'info')
    return redirect(url_for('admin.products'))

@admin_bp.route('/pedidos')
@login_required
def orders():
    orders_list = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders_list)

@admin_bp.route('/pedidos/<int:id>/status', methods=['POST'])
@login_required
def update_order_status(id):
    order = Order.query.get_or_404(id)
    order.order_status = request.form.get('order_status', order.order_status)
    order.payment_status = request.form.get('payment_status', order.payment_status)
    db.session.commit()
    flash(f'Status do Pedido #{order.order_number} atualizado.', 'success')
    return redirect(url_for('admin.orders'))

@admin_bp.route('/clientes')
@login_required
def customers():
    customer_list = Customer.query.order_by(Customer.created_at.desc()).all()
    return render_template('admin/customers.html', customers=customer_list)

@admin_bp.route('/relatorios')
@login_required
def reports():
    total_sales = db.session.query(db.func.sum(Order.total)).filter(Order.payment_status == 'Pago').scalar() or 294432.00
    top_products = Product.query.order_by(Product.stock.asc()).limit(5).all()
    return render_template('admin/reports.html', total_sales=total_sales, top_products=top_products)

@admin_bp.route('/personalizar-home', methods=['GET', 'POST'])
@login_required
def homepage_settings():
    if request.method == 'POST':
        editable_fields = [
            'store_name', 'store_subtitle', 'whatsapp_number', 'whatsapp_message',
            'topbar_enabled', 'topbar_text',
            'hero_tag', 'hero_title_prefix', 'hero_title_highlight', 'hero_subtitle',
            'hero_btn1_text', 'hero_btn1_link', 'hero_btn2_text', 'hero_image_url',
            'badge1_icon', 'badge1_title', 'badge1_sub',
            'badge2_icon', 'badge2_title', 'badge2_sub',
            'badge3_icon', 'badge3_title', 'badge3_sub',
            'badge4_icon', 'badge4_title', 'badge4_sub',
            'featured_section_title', 'featured_section_subtitle',
            'promo_tag', 'promo_title', 'promo_subtitle',
            'promo_btn_text', 'promo_btn_link',
            'promo_stat_number', 'promo_stat_label', 'promo_stat_desc',
            'nav_item1_label', 'nav_item1_link', 'nav_item1_enabled',
            'nav_item2_label', 'nav_item2_link', 'nav_item2_enabled',
            'nav_item3_label', 'nav_item3_link', 'nav_item3_enabled',
            'nav_item4_label', 'nav_item4_link', 'nav_item4_enabled',
            'nav_item5_label', 'nav_item5_link', 'nav_item5_enabled',
            'nav_item6_label', 'nav_item6_link', 'nav_item6_enabled',
            'footer_about'
        ]
        
        for field in editable_fields:
            if field in ['topbar_enabled', 'nav_item1_enabled', 'nav_item2_enabled', 'nav_item3_enabled', 'nav_item4_enabled', 'nav_item5_enabled', 'nav_item6_enabled']:
                val = 'true' if field in request.form else 'false'
            else:
                val = request.form.get(field, '').strip()
            Setting.set_val(field, val)
            
        flash('Configurações da Tela Principal atualizadas com sucesso!', 'success')
        return redirect(url_for('admin.homepage_settings'))
        
    current_settings = Setting.get_all_dict()
    return render_template('admin/homepage_settings.html', settings=current_settings)

