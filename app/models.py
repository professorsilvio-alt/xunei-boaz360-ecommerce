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

    DEFAULTS = {
        'store_name': 'iPhone Prime',
        'agency_name': 'Boaz360 Soluções Tecnológicas',
        'store_subtitle': 'Xunei • Boaz360',
        'whatsapp_number': '5511945956609',
        'whatsapp_message': 'Olá! Gostaria de consultar modelos de iPhone disponíveis.',
        'topbar_enabled': 'true',
        'topbar_text': '✦ TECNOLOGIA, INOVAÇÃO E GESTÃO PARA ACELERAR RESULTADOS • GARANTIA DE 90 DIAS • PARCELAMENTO EM ATÉ 18X',
        'hero_tag': 'LANÇAMENTO OFICIAL APPLE 2025',
        'hero_title_prefix': 'iPhones que elevam',
        'hero_title_highlight': 'suas possibilidades.',
        'hero_subtitle': 'A experiência definitiva em performance, câmeras profissionais de 48 MP e acabamento aeroespacial em Titânio. Novos lacrados e seminovos certificados com 90 dias de garantia.',
        'hero_btn1_text': 'Ver Produtos',
        'hero_btn1_link': '/catalogo',
        'hero_btn2_text': 'Falar com Especialista',
        'hero_image_url': 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=900&auto=format&fit=crop&q=85',
        'badge1_icon': '🛡️',
        'badge1_title': 'Garantia 90 dias',
        'badge1_sub': 'Total Boaz360',
        'badge2_icon': '🔒',
        'badge2_title': '100% Seguro',
        'badge2_sub': 'Mercado Pago',
        'badge3_icon': '💳',
        'badge3_title': 'Até 18x',
        'badge3_sub': 'Sem juros no PIX/Cartão',
        'badge4_icon': '⚡',
        'badge4_title': 'Envio Imediato',
        'badge4_sub': 'Rastreio em tempo real',
        'featured_section_title': 'Modelos em Destaque',
        'featured_section_subtitle': 'Os aparelhos mais cobiçados com condições exclusivas de pagamento.',
        'promo_tag': 'SELEÇÃO PREMIUM',
        'promo_title': 'Seminovos Grau A+ com Garantia de 90 Dias',
        'promo_subtitle': 'Todos os nossos seminovos passam por 32 testes rigorosos de bancada pela equipe técnica Boaz360. Saúde de bateria garantida acima de 90%, peças 100% originais e nota de transferência.',
        'promo_btn_text': 'Ver Seminovos Disponíveis',
        'promo_btn_link': '/catalogo?condition=Seminovo',
        'promo_stat_number': '32+',
        'promo_stat_label': 'Pontos de Inspeção Técnica',
        'promo_stat_desc': 'Face ID, Câmeras, Bateria, Tela OLED',
        'nav_item1_label': 'Início',
        'nav_item1_link': '/',
        'nav_item1_enabled': 'true',
        'nav_item2_label': 'iPhones',
        'nav_item2_link': '/catalogo',
        'nav_item2_enabled': 'true',
        'nav_item3_label': 'Seminovos',
        'nav_item3_link': '/catalogo?condition=Seminovo',
        'nav_item3_enabled': 'true',
        'nav_item4_label': 'Acessórios',
        'nav_item4_link': '/catalogo?q=AirPods',
        'nav_item4_enabled': 'true',
        'nav_item5_label': 'Atendimento',
        'nav_item5_link': 'whatsapp',
        'nav_item5_enabled': 'true',
        'nav_item6_label': '',
        'nav_item6_link': '',
        'nav_item6_enabled': 'false',
        'footer_about': 'Plataforma exclusiva de iPhones novos e seminovos certificados com padrão internacional de qualidade e garantia estendida.',
        # Notificações e Canais
        'notify_email_enabled': 'true',
        'notify_whatsapp_enabled': 'true',
        'smtp_host': '',
        'smtp_port': '587',
        'smtp_user': '',
        'smtp_password': '',
        'smtp_from_email': 'pedidos@boaz360.com',
        'smtp_from_name': 'iPhone Prime • Xunei & Boaz360',
        'smtp_use_tls': 'true',
        'whatsapp_webhook_url': '',
        'whatsapp_webhook_token': '',
        'admin_notify_email': 'contato@boaz360.com',
        'admin_notify_phone': '5511945956609',
        'notify_on_order_created': 'true',
        'notify_on_payment_confirmed': 'true',
        'notify_on_order_shipped': 'true',
        'notify_on_low_stock': 'true',
        'low_stock_threshold': '2'
    }

    @classmethod
    def get_all_dict(cls):
        result = cls.DEFAULTS.copy()
        try:
            settings = cls.query.all()
            for s in settings:
                if s.key:
                    result[s.key] = s.value if s.value is not None else ''
        except Exception:
            pass
        return result

    @classmethod
    def get_val(cls, key, default=None):
        try:
            s = cls.query.filter_by(key=key).first()
            if s and s.value is not None:
                return s.value
        except Exception:
            pass
        return default if default is not None else cls.DEFAULTS.get(key, '')

    @classmethod
    def set_val(cls, key, value):
        s = cls.query.filter_by(key=key).first()
        if not s:
            s = cls(key=key, value=str(value) if value is not None else '')
            db.session.add(s)
        else:
            s.value = str(value) if value is not None else ''
        db.session.commit()


class NotificationLog(db.Model):
    __tablename__ = 'notification_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    channel = db.Column(db.String(20), nullable=False) # email, whatsapp
    event_type = db.Column(db.String(50), nullable=False) # order_created, payment_confirmed, order_shipped, low_stock, test
    recipient = db.Column(db.String(120), nullable=False)
    recipient_name = db.Column(db.String(150), nullable=True)
    subject = db.Column(db.String(255), nullable=True)
    content_preview = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='sent') # sent, simulated, failed
    error_message = db.Column(db.Text, nullable=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    order = db.relationship('Order', backref=db.backref('notification_logs', lazy=True, cascade="all, delete-orphan"))

    @property
    def formatted_created_at(self):
        if not self.created_at:
            return ""
        return self.created_at.strftime('%d/%m/%Y %H:%M:%S')

