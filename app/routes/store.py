import urllib.parse
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session
from ..models import db, Product, Order, OrderItem, Customer, Coupon

store_bp = Blueprint('store', __name__)

@store_bp.route('/')
def index():
    featured_products = Product.query.filter_by(featured=True).limit(6).all()
    if not featured_products:
        featured_products = Product.query.order_by(Product.id.desc()).limit(6).all()
        
    new_releases = Product.query.filter(Product.model.like('%16%')).limit(4).all()
    if not new_releases:
        new_releases = Product.query.order_by(Product.price.desc()).limit(4).all()
        
    seminovos = Product.query.filter(Product.condition.like('%Seminovo%')).limit(4).all()
    
    return render_template(
        'index.html',
        featured_products=featured_products,
        new_releases=new_releases,
        seminovos=seminovos
    )

@store_bp.route('/catalogo')
def catalog():
    query = Product.query
    
    # Filter by model
    model = request.args.get('model')
    if model:
        query = query.filter(Product.model.ilike(f'%{model}%'))
        
    # Filter by storage
    storage = request.args.get('storage')
    if storage:
        query = query.filter(Product.storage == storage)
        
    # Filter by condition
    condition = request.args.get('condition')
    if condition:
        query = query.filter(Product.condition.ilike(f'%{condition}%'))
        
    # Filter by color
    color = request.args.get('color')
    if color:
        query = query.filter(Product.color.ilike(f'%{color}%'))
        
    # Filter by price range
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
        
    # Search query
    search = request.args.get('q')
    if search:
        query = query.filter(
            (Product.name.ilike(f'%{search}%')) |
            (Product.model.ilike(f'%{search}%')) |
            (Product.description.ilike(f'%{search}%'))
        )
        
    # Sorting
    sort = request.args.get('sort', 'featured')
    if sort == 'price_asc':
        query = query.order_by(Product.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Product.price.desc())
    elif sort == 'newest':
        query = query.order_by(Product.id.desc())
    else:
        query = query.order_by(Product.featured.desc(), Product.id.desc())
        
    products = query.all()
    
    # Pre-fetch distinct options for filters
    all_models = [m[0] for m in db.session.query(Product.model).distinct().all()]
    all_storages = ['128GB', '256GB', '512GB', '1TB']
    all_conditions = ['Novo Lacrado', 'Seminovo Premium A+', 'Vitrine']
    all_colors = [c[0] for c in db.session.query(Product.color).distinct().all()]
    
    return render_template(
        'catalog.html',
        products=products,
        models=all_models,
        storages=all_storages,
        conditions=all_conditions,
        colors=all_colors,
        selected_model=model,
        selected_storage=storage,
        selected_condition=condition,
        selected_color=color,
        selected_sort=sort,
        search_query=search
    )

@store_bp.route('/produto/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    
    # Find sibling variants (same model, different colors/storages)
    related_products = Product.query.filter(
        Product.model == product.model,
        Product.id != product.id
    ).limit(4).all()
    
    if not related_products:
        related_products = Product.query.filter(Product.id != product.id).order_by(Product.id.desc()).limit(4).all()
        
    return render_template(
        'product.html',
        product=product,
        related_products=related_products
    )

@store_bp.route('/carrinho')
def cart():
    return render_template('cart.html')

@store_bp.route('/checkout')
def checkout():
    return render_template('checkout.html')

@store_bp.route('/pedido/<string:order_number>')
def order_success(order_number):
    order = Order.query.filter_by(order_number=order_number).first_or_404()
    return render_template('success.html', order=order)

@store_bp.route('/falar-especialista/<int:product_id>')
def whatsapp_product(product_id):
    product = Product.query.get_or_404(product_id)
    whatsapp = current_app.config.get('WHATSAPP_NUMBER', '5511945956609')
    msg = (
        f"Olá! Tenho interesse no *{product.name}* ({product.storage} - {product.color})\n"
        f"Condição: *{product.condition}*\n"
        f"Valor: *R$ {product.current_price:,.2f}*\n"
        f"Gostaria de tirar dúvidas sobre disponibilidade e formas de pagamento."
    )
    url = f"https://api.whatsapp.com/send?phone={whatsapp}&text={urllib.parse.quote(msg)}"
    return redirect(url)
