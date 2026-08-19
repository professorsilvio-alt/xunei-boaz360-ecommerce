import os
from app import create_app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"==================================================")
    print(f"🚀 Boaz360 & Xunei - Plataforma E-commerce Premium")
    print(f"🌐 Servidor rodando em: http://127.0.0.1:{port}")
    print(f"🔑 Painel Admin em: http://127.0.0.1:{port}/admin (admin@boaz360.com / admin123)")
    print(f"==================================================")
    app.run(host='0.0.0.0', port=port, debug=True)
