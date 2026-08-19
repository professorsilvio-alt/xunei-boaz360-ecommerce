import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add root folder to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.models import db, User, Product, Customer, Order, OrderItem, Coupon

app = create_app()

def seed_database():
    with app.app_context():
        print("Criando tabelas no banco de dados...")
        db.create_all()
        
        # 1. Admin User
        admin = User.query.filter_by(email='admin@boaz360.com').first()
        if not admin:
            admin = User(
                name='Administrador Boaz360',
                email='admin@boaz360.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Usuário Admin criado: admin@boaz360.com / admin123")
            
        # 2. Coupons
        coupons_data = [
            {'code': 'PRIME10', 'discount_percent': 10.0, 'min_purchase': 3000.0},
            {'code': 'BOAZ500', 'discount_amount': 500.0, 'min_purchase': 5000.0},
            {'code': 'XUNEIPRO', 'discount_percent': 5.0, 'min_purchase': 2000.0},
            {'code': 'BEMVINDO', 'discount_amount': 200.0, 'min_purchase': 1000.0}
        ]
        for c_data in coupons_data:
            if not Coupon.query.filter_by(code=c_data['code']).first():
                db.session.add(Coupon(**c_data))
        print("Cupons promocionais cadastrados.")
        
        # 3. Products (iPhones Apple Premium)
        products_data = [
            {
                'model': 'iPhone 16 Pro Max',
                'name': 'iPhone 16 Pro Max 256GB - Titânio Natural',
                'slug': 'iphone-16-pro-max-256gb-titanio-natural',
                'storage': '256GB',
                'color': 'Titânio Natural',
                'color_hex': '#9e978e',
                'condition': 'Novo Lacrado',
                'battery_health': 100,
                'price': 9499.00,
                'sale_price': 8999.00,
                'stock': 12,
                'featured': True,
                'image_url': 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800&auto=format&fit=crop&q=80',
                'description': 'O iPhone 16 Pro Max traz estrutura em titânio grau 5, botão de Controle da Câmera, chip A18 Pro ultrarrápido e a maior autonomia de bateria já vista em um iPhone. Câmera Fusion de 48 MP com teleobjetiva de 5x.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 16 Pro Max',
                'name': 'iPhone 16 Pro Max 512GB - Titânio Preto',
                'slug': 'iphone-16-pro-max-512gb-titanio-preto',
                'storage': '512GB',
                'color': 'Titânio Preto',
                'color_hex': '#353535',
                'condition': 'Novo Lacrado',
                'battery_health': 100,
                'price': 10999.00,
                'sale_price': 10499.00,
                'stock': 8,
                'featured': True,
                'image_url': 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800&auto=format&fit=crop&q=80',
                'description': 'Máxima performance e capacidade profissional. Estrutura em titânio preto espacial, gravação em 4K Dolby Vision a 120 qps e microfones com qualidade de estúdio.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 16 Pro',
                'name': 'iPhone 16 Pro 256GB - Titânio Branco',
                'slug': 'iphone-16-pro-256gb-titanio-branco',
                'storage': '256GB',
                'color': 'Titânio Branco',
                'color_hex': '#e2e4e1',
                'condition': 'Novo Lacrado',
                'battery_health': 100,
                'price': 8299.00,
                'sale_price': 7699.00,
                'stock': 15,
                'featured': True,
                'image_url': 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800&auto=format&fit=crop&q=80',
                'description': 'Design refinado e compacto com tela Super Retina XDR de 6,3 polegadas e bordas ultrafinas. Potência total do processador A18 Pro.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 16',
                'name': 'iPhone 16 128GB - Ultramarino',
                'slug': 'iphone-16-128gb-ultramarino',
                'storage': '128GB',
                'color': 'Ultramarino',
                'color_hex': '#4a69bd',
                'condition': 'Novo Lacrado',
                'battery_health': 100,
                'price': 6499.00,
                'sale_price': 5999.00,
                'stock': 10,
                'featured': True,
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800&auto=format&fit=crop&q=80',
                'description': 'Conheça o iPhone 16. Com Controle da Câmera, câmera Fusion de 48 MP com duas lentes em uma e chip A18 de última geração.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 15 Pro Max',
                'name': 'iPhone 15 Pro Max 256GB - Titânio Azul',
                'slug': 'iphone-15-pro-max-256gb-titanio-azul',
                'storage': '256GB',
                'color': 'Titânio Azul',
                'color_hex': '#2c3e50',
                'condition': 'Seminovo Premium A+',
                'battery_health': 98,
                'price': 7499.00,
                'sale_price': 6999.00,
                'stock': 6,
                'featured': True,
                'image_url': 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800&auto=format&fit=crop&q=80',
                'description': 'Seminovo certificado com 98% de saúde de bateria. Totalmente testado pela Boaz360 com 90 dias de garantia total. Sem marcas de uso.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 15 Pro',
                'name': 'iPhone 15 Pro 128GB - Titânio Preto',
                'slug': 'iphone-15-pro-128gb-titanio-preto',
                'storage': '128GB',
                'color': 'Titânio Preto',
                'color_hex': '#2f3542',
                'condition': 'Seminovo Premium A+',
                'battery_health': 96,
                'price': 6299.00,
                'sale_price': 5899.00,
                'stock': 7,
                'featured': False,
                'image_url': 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800&auto=format&fit=crop&q=80',
                'description': 'Seminovo grau A+ com chip A17 Pro, conector USB-C 3.0 e acabamento aeroespacial em titânio.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 15',
                'name': 'iPhone 15 128GB - Preto',
                'slug': 'iphone-15-128gb-preto',
                'storage': '128GB',
                'color': 'Preto',
                'color_hex': '#1e272e',
                'condition': 'Seminovo Premium A+',
                'battery_health': 97,
                'price': 4899.00,
                'sale_price': 4599.00,
                'stock': 9,
                'featured': False,
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800&auto=format&fit=crop&q=80',
                'description': 'Dynamic Island, câmera principal de 48 MP e conector USB-C com saúde de bateria acima de 95%.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 14 Pro Max',
                'name': 'iPhone 14 Pro Max 128GB - Roxo Profundo',
                'slug': 'iphone-14-pro-max-128gb-roxo-profundo',
                'storage': '128GB',
                'color': 'Roxo Profundo',
                'color_hex': '#4834d4',
                'condition': 'Seminovo Premium A+',
                'battery_health': 94,
                'price': 5399.00,
                'sale_price': 4999.00,
                'stock': 5,
                'featured': False,
                'image_url': 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800&auto=format&fit=crop&q=80',
                'description': 'Tela Sempre Ativa de 120Hz ProMotion, Dynamic Island e acabamento em aço cirúrgico.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 14',
                'name': 'iPhone 14 128GB - Estelar',
                'slug': 'iphone-14-128gb-estelar',
                'storage': '128GB',
                'color': 'Estelar',
                'color_hex': '#f5f6fa',
                'condition': 'Seminovo Premium A+',
                'battery_health': 93,
                'price': 4199.00,
                'sale_price': 3899.00,
                'stock': 11,
                'featured': False,
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800&auto=format&fit=crop&q=80',
                'description': 'Excelente custo-benefício. Câmera dupla avançada com Modo Cinema e gravação 4K.',
                'category': 'iPhone'
            },
            {
                'model': 'iPhone 13',
                'name': 'iPhone 13 128GB - Meia-Noite',
                'slug': 'iphone-13-128gb-meia-noite',
                'storage': '128GB',
                'color': 'Meia-Noite',
                'color_hex': '#192a56',
                'condition': 'Seminovo Premium A+',
                'battery_health': 91,
                'price': 3599.00,
                'sale_price': 3299.00,
                'stock': 14,
                'featured': False,
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800&auto=format&fit=crop&q=80',
                'description': 'Um dos maiores sucessos da Apple. Tela OLED Super Retina XDR e chip A15 Bionic super rápido.',
                'category': 'iPhone'
            },
            {
                'model': 'AirPods Pro 2',
                'name': 'AirPods Pro (2ª Geração) com estojo MagSafe USB-C',
                'slug': 'airpods-pro-2-magsafe-usbc',
                'storage': 'Estojo MagSafe',
                'color': 'Branco',
                'color_hex': '#ffffff',
                'condition': 'Novo Lacrado',
                'battery_health': 100,
                'price': 2199.00,
                'sale_price': 1899.00,
                'stock': 20,
                'featured': True,
                'image_url': 'https://images.unsplash.com/photo-1600294037681-c80b4cb5b434?w=800&auto=format&fit=crop&q=80',
                'description': 'Cancelamento Ativo de Ruído até 2x melhor, Áudio Espacial Personalizado e estojo com conector USB-C.',
                'category': 'Acessórios'
            }
        ]
        
        for p_data in products_data:
            existing = Product.query.filter_by(slug=p_data['slug']).first()
            if not existing:
                db.session.add(Product(**p_data))
                
        db.session.commit()
        print("Catálogo de produtos povoado com sucesso.")
        
        # 4. Sample Customers & Orders for Executive Dashboard
        sample_customers = [
            {'name': 'Lucas Silveira', 'email': 'lucas.silveira@gmail.com', 'phone': '(11) 98877-6655', 'cpf': '321.654.987-00', 'address_city': 'São Paulo', 'address_state': 'SP'},
            {'name': 'Mariana Castro', 'email': 'mariana.castro@outlook.com', 'phone': '(21) 97766-5544', 'cpf': '456.789.123-11', 'address_city': 'Rio de Janeiro', 'address_state': 'RJ'},
            {'name': 'Rodrigo Albuquerque', 'email': 'rodrigo.alb@uol.com.br', 'phone': '(31) 96655-4433', 'cpf': '789.123.456-22', 'address_city': 'Belo Horizonte', 'address_state': 'MG'},
            {'name': 'Juliana Duarte', 'email': 'ju.duarte@empresa.com.br', 'phone': '(41) 95544-3322', 'cpf': '159.357.486-33', 'address_city': 'Curitiba', 'address_state': 'PR'},
            {'name': 'Carlos Eduardo Mendonça', 'email': 'carlos.mendonca@gmail.com', 'phone': '(11) 94433-2211', 'cpf': '951.753.852-44', 'address_city': 'Campinas', 'address_state': 'SP'}
        ]
        
        cust_objs = []
        for c in sample_customers:
            cust = Customer.query.filter_by(email=c['email']).first()
            if not cust:
                cust = Customer(**c)
                db.session.add(cust)
                db.session.flush()
            cust_objs.append(cust)
            
        p1 = Product.query.filter_by(model='iPhone 16 Pro Max').first()
        p2 = Product.query.filter_by(model='iPhone 15 Pro Max').first()
        p3 = Product.query.filter_by(model='AirPods Pro 2').first()
        
        if cust_objs and p1 and p2:
            # Order 1 (Paid)
            if not Order.query.filter_by(order_number='BX-20250516-9812A').first():
                o1 = Order(
                    order_number='BX-20250516-9812A',
                    customer_id=cust_objs[0].id,
                    subtotal=8999.00,
                    discount=500.00,
                    shipping_cost=0.0,
                    total=8499.00,
                    payment_method='PIX',
                    payment_status='Pago',
                    order_status='Em Separação',
                    mercadopago_id='MP-9823746198',
                    created_at=datetime.utcnow() - timedelta(hours=2)
                )
                db.session.add(o1)
                db.session.flush()
                db.session.add(OrderItem(order_id=o1.id, product_id=p1.id, product_name=p1.name, storage=p1.storage, color=p1.color, condition=p1.condition, quantity=1, unit_price=8999.00, total_price=8999.00))
                
            # Order 2 (Paid with Cart + AirPods)
            if not Order.query.filter_by(order_number='BX-20250516-7451B').first():
                o2 = Order(
                    order_number='BX-20250516-7451B',
                    customer_id=cust_objs[1].id,
                    subtotal=10898.00,
                    discount=0.0,
                    shipping_cost=0.0,
                    total=10898.00,
                    payment_method='Cartão de Crédito',
                    payment_status='Pago',
                    order_status='Enviado',
                    installments=12,
                    mercadopago_id='MP-1029384756',
                    created_at=datetime.utcnow() - timedelta(hours=5)
                )
                db.session.add(o2)
                db.session.flush()
                db.session.add(OrderItem(order_id=o2.id, product_id=p1.id, product_name=p1.name, storage=p1.storage, color=p1.color, condition=p1.condition, quantity=1, unit_price=8999.00, total_price=8999.00))
                if p3:
                    db.session.add(OrderItem(order_id=o2.id, product_id=p3.id, product_name=p3.name, storage=p3.storage, color=p3.color, condition=p3.condition, quantity=1, unit_price=1899.00, total_price=1899.00))
                    
            # Order 3 (Pendente PIX)
            if not Order.query.filter_by(order_number='BX-20250516-3390C').first():
                o3 = Order(
                    order_number='BX-20250516-3390C',
                    customer_id=cust_objs[2].id,
                    subtotal=6999.00,
                    discount=0.0,
                    shipping_cost=0.0,
                    total=6999.00,
                    payment_method='PIX',
                    payment_status='Pendente',
                    order_status='Novo',
                    mercadopago_id='MP-5544332211',
                    created_at=datetime.utcnow() - timedelta(minutes=45)
                )
                db.session.add(o3)
                db.session.flush()
                db.session.add(OrderItem(order_id=o3.id, product_id=p2.id, product_name=p2.name, storage=p2.storage, color=p2.color, condition=p2.condition, quantity=1, unit_price=6999.00, total_price=6999.00))

        db.session.commit()
        print("Banco de dados pronto com catálogo e dados operacionais!")

if __name__ == '__main__':
    seed_database()
