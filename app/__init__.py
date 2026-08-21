import os
from flask import Flask
from flask_login import LoginManager
from .models import db, User
from .config import Config, DevelopmentConfig, ProductionConfig

login_manager = LoginManager()
login_manager.login_view = 'admin.login'
login_manager.login_message = 'Por favor, faça login para acessar o painel administrativo.'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app(config_class=None):
    app = Flask(__name__)
    
    if config_class is None:
        env = os.environ.get('FLASK_ENV', 'development')
        config_class = ProductionConfig if env == 'production' else DevelopmentConfig
        
    app.config.from_object(config_class)
    
    # Initialize plugins
    db.init_app(app)
    login_manager.init_app(app)
    
    # Template filters
    @app.template_filter('currency')
    def format_currency(value):
        if value is None:
            return "R$ 0,00"
        try:
            return f"R$ {value:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        except Exception:
            return f"R$ {value}"

    @app.context_processor
    def inject_globals():
        from .models import Setting
        settings_dict = Setting.get_all_dict()
        return {
            'settings': settings_dict,
            'store_name': settings_dict.get('store_name', app.config.get('STORE_NAME', 'iPhone Prime')),
            'agency_name': settings_dict.get('agency_name', app.config.get('AGENCY_NAME', 'Boaz360 Soluções Tecnológicas')),
            'whatsapp_number': settings_dict.get('whatsapp_number', app.config.get('WHATSAPP_NUMBER', '5511945956609'))
        }

    # Register blueprints
    from .routes.store import store_bp
    from .routes.admin import admin_bp
    from .routes.api import api_bp
    
    app.register_blueprint(store_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    with app.app_context():
        db.create_all()
        
    return app
