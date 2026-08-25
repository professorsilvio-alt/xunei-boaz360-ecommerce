import smtplib
import ssl
import json
import threading
import urllib.request
import urllib.parse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from flask import render_template, current_app
from ..models import db, Setting, NotificationLog, Order, Product

def _send_email_worker(app, to_email, subject, html_content, text_content, event_type, recipient_name=None, order_id=None):
    """Executes email delivery in background thread."""
    with app.app_context():
        settings = Setting.get_all_dict()
        email_enabled = settings.get('notify_email_enabled', 'true') == 'true'
        
        if not email_enabled:
            return
            
        smtp_host = settings.get('smtp_host', '').strip()
        smtp_port = int(settings.get('smtp_port', '587') or 587)
        smtp_user = settings.get('smtp_user', '').strip()
        smtp_pass = settings.get('smtp_password', '').strip()
        from_email = settings.get('smtp_from_email', 'pedidos@boaz360.com').strip()
        from_name = settings.get('smtp_from_name', 'iPhone Prime • Xunei & Boaz360').strip()
        use_tls = settings.get('smtp_use_tls', 'true') == 'true'

        status = 'sent'
        error_msg = None

        if not smtp_host or not smtp_user:
            # Sandbox / Simulation Mode
            status = 'simulated'
            error_msg = 'Modo Simulado: SMTP não configurado no painel. O e-mail foi registrado no log com sucesso.'
        else:
            try:
                msg = MIMEMultipart('alternative')
                msg['Subject'] = subject
                msg['From'] = f"{from_name} <{from_email}>"
                msg['To'] = to_email

                part1 = MIMEText(text_content or '', 'plain', 'utf-8')
                part2 = MIMEText(html_content, 'html', 'utf-8')
                msg.attach(part1)
                msg.attach(part2)

                if smtp_port == 465:
                    context = ssl.create_default_context()
                    with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context, timeout=10) as server:
                        if smtp_pass:
                            server.login(smtp_user, smtp_pass)
                        server.sendmail(from_email, [to_email], msg.as_string())
                else:
                    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                        if use_tls:
                            server.starttls()
                        if smtp_pass:
                            server.login(smtp_user, smtp_pass)
                        server.sendmail(from_email, [to_email], msg.as_string())
            except Exception as e:
                status = 'failed'
                error_msg = f"Erro SMTP: {str(e)}"

        # Log entry
        try:
            log = NotificationLog(
                channel='email',
                event_type=event_type,
                recipient=to_email,
                recipient_name=recipient_name,
                subject=subject,
                content_preview=text_content[:500] if text_content else html_content[:500],
                status=status,
                error_message=error_msg,
                order_id=order_id
            )
            db.session.add(log)
            db.session.commit()
        except Exception as e:
            db.session.rollback()


def _send_whatsapp_worker(app, phone, message_text, event_type, recipient_name=None, order_id=None):
    """Executes WhatsApp webhook dispatch in background thread."""
    with app.app_context():
        settings = Setting.get_all_dict()
        whatsapp_enabled = settings.get('notify_whatsapp_enabled', 'true') == 'true'
        
        if not whatsapp_enabled:
            return

        webhook_url = settings.get('whatsapp_webhook_url', '').strip()
        webhook_token = settings.get('whatsapp_webhook_token', '').strip()

        status = 'sent'
        error_msg = None

        if not webhook_url:
            # Sandbox / Simulation Mode
            status = 'simulated'
            error_msg = 'Modo Simulado: Webhook WhatsApp não configurado. Mensagem registrada no log.'
        else:
            try:
                payload = json.dumps({
                    'phone': phone.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', ''),
                    'message': message_text,
                    'event': event_type,
                    'order_id': order_id,
                    'timestamp': datetime.utcnow().isoformat()
                }).encode('utf-8')

                req = urllib.request.Request(
                    webhook_url,
                    data=payload,
                    headers={
                        'Content-Type': 'application/json',
                        'User-Agent': 'Boaz360-Notifier/1.0',
                        'Authorization': f"Bearer {webhook_token}" if webhook_token else ''
                    }
                )
                with urllib.request.urlopen(req, timeout=8) as response:
                    if response.status not in (200, 201, 202, 204):
                        status = 'failed'
                        error_msg = f"Webhook retornou HTTP {response.status}"
            except Exception as e:
                status = 'failed'
                error_msg = f"Erro Webhook WhatsApp: {str(e)}"

        # Log entry
        try:
            log = NotificationLog(
                channel='whatsapp',
                event_type=event_type,
                recipient=phone,
                recipient_name=recipient_name,
                subject=f"WhatsApp: {event_type}",
                content_preview=message_text[:500],
                status=status,
                error_message=error_msg,
                order_id=order_id
            )
            db.session.add(log)
            db.session.commit()
        except Exception as e:
            db.session.rollback()


def send_email_async(to_email, subject, html_content, text_content=None, event_type='general', recipient_name=None, order_id=None):
    """Spawns a thread to send an email asynchronously."""
    app = current_app._get_current_object()
    thread = threading.Thread(
        target=_send_email_worker,
        args=(app, to_email, subject, html_content, text_content, event_type, recipient_name, order_id)
    )
    thread.daemon = True
    thread.start()


def send_whatsapp_async(phone, message_text, event_type='general', recipient_name=None, order_id=None):
    """Spawns a thread to trigger WhatsApp webhook asynchronously."""
    app = current_app._get_current_object()
    thread = threading.Thread(
        target=_send_whatsapp_worker,
        args=(app, phone, message_text, event_type, recipient_name, order_id)
    )
    thread.daemon = True
    thread.start()


# High-Level Event Triggers

def notify_order_created(order):
    """Dispatches order created notifications to customer and store administrator."""
    settings = Setting.get_all_dict()
    if settings.get('notify_on_order_created', 'true') != 'true':
        return

    # 1. Customer Email
    if order.customer and order.customer.email:
        subject = f"✦ Pedido #{order.order_number} Recebido com Sucesso - {settings.get('store_name', 'iPhone Prime')}"
        html_content = render_template('emails/order_created.html', order=order, settings=settings)
        text_content = (
            f"Olá {order.customer.name},\n\n"
            f"Recebemos seu pedido #{order.order_number}.\n"
            f"Total: R$ {order.total:,.2f}\n"
            f"Forma de Pagamento: {order.payment_method} ({order.payment_status})\n\n"
            f"Acompanhe seu pedido em nosso portal."
        )
        send_email_async(
            to_email=order.customer.email,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type='order_created',
            recipient_name=order.customer.name,
            order_id=order.id
        )

    # 2. Customer WhatsApp Message
    if order.customer and order.customer.phone:
        items_desc = ", ".join([f"{item.quantity}x {item.product_name}" for item in order.items])
        wa_message = (
            f"✦ *{settings.get('store_name', 'iPhone Prime')}* ✦\n\n"
            f"Olá, *{order.customer.name}*!\n"
            f"Seu pedido *#{order.order_number}* foi registrado com sucesso.\n\n"
            f"📦 *Itens:* {items_desc}\n"
            f"💰 *Total:* R$ {order.total:,.2f}\n"
            f"💳 *Status:* {order.payment_status} ({order.payment_method})\n\n"
            f"Acompanhe o status do seu pedido ou fale com nosso especialista Boaz360."
        )
        send_whatsapp_async(
            phone=order.customer.phone,
            message_text=wa_message,
            event_type='order_created',
            recipient_name=order.customer.name,
            order_id=order.id
        )

    # 3. Admin Notification (Email & WhatsApp alert to store manager)
    admin_email = settings.get('admin_notify_email', '').strip()
    if admin_email:
        admin_subject = f"🚨 NOVO PEDIDO: #{order.order_number} - R$ {order.total:,.2f}"
        admin_text = f"Novo pedido recebido de {order.customer.name} ({order.customer.phone}) no valor de R$ {order.total:,.2f}."
        send_email_async(
            to_email=admin_email,
            subject=admin_subject,
            html_content=render_template('emails/order_created.html', order=order, settings=settings),
            text_content=admin_text,
            event_type='admin_new_order',
            recipient_name='Administrador Loja',
            order_id=order.id
        )


def notify_payment_confirmed(order):
    """Dispatches payment confirmed notifications."""
    settings = Setting.get_all_dict()
    if settings.get('notify_on_payment_confirmed', 'true') != 'true':
        return

    if order.customer and order.customer.email:
        subject = f"✓ Pagamento Aprovado: Pedido #{order.order_number} - {settings.get('store_name', 'iPhone Prime')}"
        html_content = render_template('emails/payment_confirmed.html', order=order, settings=settings)
        text_content = (
            f"Olá {order.customer.name},\n\n"
            f"O pagamento do seu pedido #{order.order_number} foi confirmado com sucesso!\n"
            f"Seu aparelho já está na fase de separação técnica com garantia Boaz360 de 90 dias."
        )
        send_email_async(
            to_email=order.customer.email,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type='payment_confirmed',
            recipient_name=order.customer.name,
            order_id=order.id
        )

    if order.customer and order.customer.phone:
        wa_message = (
            f"✓ *PAGAMENTO APROVADO* - Pedido *#{order.order_number}*\n\n"
            f"Excelente notícia, *{order.customer.name}*!\n"
            f"Confirmamos o recebimento de *R$ {order.total:,.2f}*.\n"
            f"Seu aparelho entrou na bancada de testes e separação Boaz360."
        )
        send_whatsapp_async(
            phone=order.customer.phone,
            message_text=wa_message,
            event_type='payment_confirmed',
            recipient_name=order.customer.name,
            order_id=order.id
        )


def notify_order_shipped(order, tracking_code=None):
    """Dispatches order shipped notifications."""
    settings = Setting.get_all_dict()
    if settings.get('notify_on_order_shipped', 'true') != 'true':
        return

    code = tracking_code or f"BX-{order.order_number[-6:]}"

    if order.customer and order.customer.email:
        subject = f"🚀 Pedido Despachado: #{order.order_number} (Rastreio: {code})"
        html_content = render_template('emails/order_shipped.html', order=order, tracking_code=code, settings=settings)
        text_content = (
            f"Olá {order.customer.name},\n\n"
            f"Seu pedido #{order.order_number} foi despachado!\n"
            f"Código de rastreamento: {code}\n\n"
            f"Acompanhe a entrega com seguro total Boaz360."
        )
        send_email_async(
            to_email=order.customer.email,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type='order_shipped',
            recipient_name=order.customer.name,
            order_id=order.id
        )

    if order.customer and order.customer.phone:
        wa_message = (
            f"🚀 *PEDIDO DESPACHADO* - #{order.order_number}\n\n"
            f"Olá, *{order.customer.name}*!\n"
            f"Seu pacote está em trânsito com seguro total.\n"
            f"📍 *Código de Rastreio:* `{code}`"
        )
        send_whatsapp_async(
            phone=order.customer.phone,
            message_text=wa_message,
            event_type='order_shipped',
            recipient_name=order.customer.name,
            order_id=order.id
        )


def notify_low_stock(product):
    """Dispatches low stock alert to administrator."""
    settings = Setting.get_all_dict()
    if settings.get('notify_on_low_stock', 'true') != 'true':
        return

    admin_email = settings.get('admin_notify_email', '').strip()
    if admin_email:
        subject = f"⚠️ ALERTA DE ESTOQUE BAIXO: {product.name} ({product.stock} un restante)"
        html_content = render_template('emails/low_stock.html', product=product, settings=settings)
        text_content = f"Alerta: O produto {product.name} atingiu {product.stock} unidades em estoque."
        send_email_async(
            to_email=admin_email,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type='low_stock',
            recipient_name='Administrador Loja'
        )


def generate_whatsapp_order_link(order, event_type='order_created'):
    """Generates direct WhatsApp link for manual operator messaging."""
    settings = Setting.get_all_dict()
    phone = order.customer.phone.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '')
    if not phone.startswith('55') and len(phone) in (10, 11):
        phone = f"55{phone}"
        
    if event_type == 'payment_confirmed':
        text = (
            f"Olá {order.customer.name}! Passando para confirmar que o pagamento do seu pedido *#{order.order_number}* "
            f"foi aprovado! Seu iPhone já está na bancada de preparação Boaz360."
        )
    elif event_type == 'order_shipped':
        text = (
            f"Olá {order.customer.name}! Seu pedido *#{order.order_number}* foi despachado com seguro total. "
            f"Código de rastreamento: *BX-{order.order_number[-6:]}*."
        )
    else:
        text = (
            f"Olá {order.customer.name}! Recebemos seu pedido *#{order.order_number}* no valor de *R$ {order.total:,.2f}*. "
            f"Qualquer dúvida sobre a entrega estamos à disposição!"
        )
        
    return f"https://api.whatsapp.com/send?phone={phone}&text={urllib.parse.quote(text)}"
