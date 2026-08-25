import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from ..models import db, Product, Customer, Order, OrderItem, Coupon

api_bp = Blueprint('api', __name__)

@api_bp.route('/cart/items', methods=['POST'])
def get_cart_items():
    data = request.get_json() or {}
    items_input = data.get('items', []) # [{'id': 1, 'quantity': 2}, ...]
    
    if not items_input:
        return jsonify({'items': [], 'subtotal': 0.0, 'total': 0.0})
        
    product_ids = [item['id'] for item in items_input if 'id' in item]
    products = Product.query.filter(Product.id.in_(product_ids)).all()
    products_map = {p.id: p for p in products}
    
    results = []
    subtotal = 0.0
    
    for item in items_input:
        p_id = item.get('id')
        qty = max(1, int(item.get('quantity', 1)))
        
        if p_id in products_map:
            p = products_map[p_id]
            price = p.current_price
            item_total = price * qty
            subtotal += item_total
            
            results.append({
                'id': p.id,
                'name': p.name,
                'model': p.model,
                'storage': p.storage,
                'color': p.color,
                'condition': p.condition,
                'battery_health': p.battery_health,
                'price': price,
                'unit_price_formatted': f"R$ {price:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                'quantity': qty,
                'item_total': item_total,
                'item_total_formatted': f"R$ {item_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                'image_url': p.image_url,
                'stock': p.stock
            })
            
    return jsonify({
        'items': results,
        'subtotal': subtotal,
        'subtotal_formatted': f"R$ {subtotal:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
        'total': subtotal,
        'total_formatted': f"R$ {subtotal:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    })

@api_bp.route('/coupon/validate', methods=['POST'])
def validate_coupon():
    data = request.get_json() or {}
    code = (data.get('code') or '').strip().upper()
    subtotal = float(data.get('subtotal', 0.0))
    
    if not code:
        return jsonify({'valid': False, 'message': 'Código de cupom não informado.'}), 400
        
    coupon = Coupon.query.filter_by(code=code, active=True).first()
    if not coupon:
        return jsonify({'valid': False, 'message': 'Cupom inválido ou expirado.'}), 404
        
    if coupon.min_purchase > 0 and subtotal < coupon.min_purchase:
        return jsonify({
            'valid': False,
            'message': f'Valor mínimo de compra para este cupom é R$ {coupon.min_purchase:,.2f}'
        }), 400
        
    discount = 0.0
    if coupon.discount_percent > 0:
        discount = (subtotal * coupon.discount_percent) / 100.0
    elif coupon.discount_amount > 0:
        discount = min(coupon.discount_amount, subtotal)
        
    final_total = max(0.0, subtotal - discount)
    
    return jsonify({
        'valid': True,
        'code': coupon.code,
        'discount': discount,
        'discount_formatted': f"R$ {discount:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
        'new_total': final_total,
        'new_total_formatted': f"R$ {final_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
        'message': f'Cupom {coupon.code} aplicado com sucesso!'
    })

@api_bp.route('/checkout/process', methods=['POST'])
def process_checkout():
    data = request.get_json() or {}
    
    # Customer Data
    cust_data = data.get('customer', {})
    name = cust_data.get('name', '').strip()
    email = cust_data.get('email', '').strip()
    phone = cust_data.get('phone', '').strip()
    cpf = cust_data.get('cpf', '').strip()
    
    if not name or not email or not phone:
        return jsonify({'success': False, 'message': 'Nome, e-mail e WhatsApp são obrigatórios.'}), 400
        
    # Address
    addr = data.get('address', {})
    
    # Find or create customer
    customer = Customer.query.filter_by(email=email).first()
    if not customer:
        customer = Customer(
            name=name,
            email=email,
            phone=phone,
            cpf=cpf,
            address_street=addr.get('street'),
            address_number=addr.get('number'),
            address_complement=addr.get('complement'),
            address_neighborhood=addr.get('neighborhood'),
            address_city=addr.get('city'),
            address_state=addr.get('state'),
            address_zipcode=addr.get('zipcode')
        )
        db.session.add(customer)
        db.session.flush()
    else:
        customer.name = name
        customer.phone = phone
        if cpf: customer.cpf = cpf
        if addr.get('street'): customer.address_street = addr.get('street')
        if addr.get('number'): customer.address_number = addr.get('number')
        if addr.get('city'): customer.address_city = addr.get('city')
        if addr.get('state'): customer.address_state = addr.get('state')
        if addr.get('zipcode'): customer.address_zipcode = addr.get('zipcode')
        
    # Process Items
    items_input = data.get('items', [])
    if not items_input:
        return jsonify({'success': False, 'message': 'Carrinho vazio.'}), 400
        
    product_ids = [item['id'] for item in items_input if 'id' in item]
    products = Product.query.filter(Product.id.in_(product_ids)).all()
    products_map = {p.id: p for p in products}
    
    subtotal = 0.0
    order_items_to_create = []
    
    for item in items_input:
        p_id = item.get('id')
        qty = max(1, int(item.get('quantity', 1)))
        if p_id in products_map:
            p = products_map[p_id]
            price = p.current_price
            item_tot = price * qty
            subtotal += item_tot
            
            # Stock deduction
            if p.stock >= qty:
                p.stock -= qty
                
            order_items_to_create.append(OrderItem(
                product_id=p.id,
                product_name=p.name,
                storage=p.storage,
                color=p.color,
                condition=p.condition,
                quantity=qty,
                unit_price=price,
                total_price=item_tot
            ))
            
    # Discount calculation
    coupon_code = data.get('coupon_code', '').strip().upper()
    discount = 0.0
    if coupon_code:
        coupon = Coupon.query.filter_by(code=coupon_code, active=True).first()
        if coupon:
            if coupon.discount_percent > 0:
                discount = (subtotal * coupon.discount_percent) / 100.0
            elif coupon.discount_amount > 0:
                discount = min(coupon.discount_amount, subtotal)
            coupon.uses_count += 1
            
    shipping_cost = float(data.get('shipping_cost', 0.0))
    total = max(0.0, subtotal - discount + shipping_cost)
    
    # Generate unique order number
    order_number = f"BX-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    payment_method = data.get('payment_method', 'PIX')
    installments = int(data.get('installments', 1))
    
    order = Order(
        order_number=order_number,
        customer_id=customer.id,
        subtotal=subtotal,
        discount=discount,
        shipping_cost=shipping_cost,
        total=total,
        payment_method=payment_method,
        payment_status='Pendente' if payment_method in ['PIX', 'Boleto'] else 'Aprovado',
        order_status='Novo',
        installments=installments,
        coupon_code=coupon_code,
        mercadopago_id=f"MP-{uuid.uuid4().hex[:10].upper()}",
        notes=data.get('notes', '')
    )
    
    db.session.add(order)
    db.session.flush()
    
    for oi in order_items_to_create:
        oi.order_id = order.id
        db.session.add(oi)
        
    db.session.commit()
    
    # Trigger automatic notifications
    try:
        from ..services.notifier import notify_order_created, notify_low_stock
        from ..models import Setting
        notify_order_created(order)
        
        # Check for low stock alerts
        threshold = int(Setting.get_val('low_stock_threshold', '2') or 2)
        for p in products:
            if p.stock <= threshold:
                notify_low_stock(p)
    except Exception as e:
        current_app.logger.error(f"Erro ao disparar notificações do pedido {order.order_number}: {e}")
    
    # Simulate PIX QR Code payload
    pix_payload = {
        'qr_code_base64': 'https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=' + f"00020126580014br.gov.bcb.pix0136boaz360-xunei-pix-key-520400005303986540{total:.2f}5802BR5913BOAZ360 XUNEI6009SAO PAULO62070503***6304",
        'qr_code_text': f"00020126580014br.gov.bcb.pix0136boaz360-xunei-pix-key-520400005303986540{total:.2f}5802BR5913BOAZ360 XUNEI6009SAO PAULO62070503***6304"
    }
    
    return jsonify({
        'success': True,
        'order_number': order.order_number,
        'order_id': order.id,
        'total': total,
        'total_formatted': f"R$ {total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
        'payment_method': payment_method,
        'pix_data': pix_payload if payment_method == 'PIX' else None,
        'redirect_url': f"/pedido/{order.order_number}"
    })

@api_bp.route('/webhook/mercadopago', methods=['POST'])
def mercadopago_webhook():
    payload = request.get_json() or {}
    # Handles Mercado Pago IPN / Webhooks
    topic = payload.get('type') or payload.get('topic')
    mp_id = payload.get('data', {}).get('id')
    
    if topic == 'payment' and mp_id:
        order = Order.query.filter_by(mercadopago_id=str(mp_id)).first()
        if order and order.payment_status != 'Pago':
            order.payment_status = 'Pago'
            order.order_status = 'Em Separação'
            db.session.commit()
            
            try:
                from ..services.notifier import notify_payment_confirmed
                notify_payment_confirmed(order)
            except Exception as e:
                current_app.logger.error(f"Erro ao disparar notificação de pagamento: {e}")
            
    return jsonify({'status': 'ok'}), 200

