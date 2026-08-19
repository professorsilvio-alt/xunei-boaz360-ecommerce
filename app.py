import os
import sys

# Ensure UTF-8 output encoding on Windows console
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app import create_app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("==================================================")
    print("Boaz360 & Xunei - Plataforma E-commerce Premium")
    print(f"Servidor rodando em: http://127.0.0.1:{port}")
    print(f"Painel Admin em: http://127.0.0.1:{port}/admin (admin@boaz360.com / admin123)")
    print("==================================================")
    app.run(host='0.0.0.0', port=port, debug=True)
