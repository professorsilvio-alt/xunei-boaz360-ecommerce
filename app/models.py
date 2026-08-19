from datetime import datetime
import json
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='admin') # admin, manager, attendant
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    model = db.Column(db.String(100), nullable=False) # e.g. 'iPhone 16 Pro Max'
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    storage = db.Column(db.String(20), nullable=False) # 128GB, 256GB, 512GB, 1TB
    color = db.Column(db.String(50), nullable=False) # Titânio Natural, Preto Espacial, etc.
    color_hex = db.Column(db.String(20), default='#9E9E9E')
    condition = db.Column(db.String(50), nullable=False) # Novo Lacrado, Seminovo Premium A+, Vitrine
    battery_health = db.Column(db.Integer, default=100) # 85 - 100%
    price = db.Column(db.Float, nullable=False)
    sale_price = db.Column(db.Float, nullable=True)
    stock = db.Column(db.Integer, default=5)
    featured = db.Column(db.Boolean, default=False)
    image_url = db.Column(db.String(500), nullable=False)
    gallery = db.Column(db.Text, default='[]') # JSON array of image URLs
    description = db.Column(db.Text, nullable=True)
    specs = db.Column(db.Text, default='{}') # JSON key-values
    category = db.Column(db.String(50), default='iPhone')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def current_price(self):
        return self.sale_price if (self.sale_price and self.sale_price > 0) else self.price

    @property
    def installment_12x(self):
        return round(self.current_price / 12, 2)
        
    @property
    def gallery_list(self):
        try:
            return json.loads(self.gallery)
        except Exception:
            return []

    @property
    def specs_dict(self):
        try:
            return json.loads(self.specs)
        except Exception:
            return {}

class Customer(db.Model):
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    cpf = db.Column(db.String(20), nullable=True)
    address_street = db.Column(db.String(200), nullable=True)
    address_number = db.Column(db.String(20), nullable=True)
    address_complement = db.Column(db.String(100), nullable=True)
    address_neighborhood = db.Column(db.String(100), nullable=True)
    address_city = db.Column(db.String(100), nullable=True)
    address_state = db.Column(db.String(10), nullable=True)
    address_zipcode = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    orders = db.relationship('Order', backref='customer', lazy=True)

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(30), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    subtotal = db.Column(db.Float, nullable=False, default=0.0)
    discount = db.Column(db.Float, default=0.0)
    shipping_cost = db.Column(db.Float, default=0.0)
    total = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), default='PIX') # PIX, Cartão de Crédito, Boleto, WhatsApp
    payment_status = db.Column(db.String(50), default='Pendente') # Pendente, Pago, Cancelado, Recusado
    order_status = db.Column(db.String(50), default='Novo') # Novo, Em Separação, Enviado, Entregue, Cancelado
    mercadopago_id = db.Column(db.String(100), nullable=True)
    installments = db.Column(db.Integer, default=1)
    coupon_code = db.Column(db.String(50), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade="all, delete-orphan")

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    product_name = db.Column(db.String(200), nullable=False)
    storage = db.Column(db.String(20), nullable=True)
    color = db.Column(db.String(50), nullable=True)
    condition = db.Column(db.String(50), nullable=True)
    quantity = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

class Coupon(db.Model):
    __tablename__ = 'coupons'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    discount_percent = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    min_purchase = db.Column(db.Float, default=0.0)
    active = db.Column(db.Boolean, default=True)
    uses_count = db.Column(db.Integer, default=0)

class Setting(db.Model):
    __tablename__ = 'settings'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)
