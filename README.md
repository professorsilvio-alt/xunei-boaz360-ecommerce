# 📱 iPhone Prime - Plataforma E-Commerce Premium Xunei / Boaz360

> **Tecnologia, Inovação e Gestão para Acelerar Resultados.**  
> Desenvolvido por **Boaz360 Soluções Tecnológicas e Gestão Empresarial** para o cliente **Xunei**.

---

## 🌟 Visão Geral

Plataforma completa de comércio eletrônico voltada exclusivamente para a venda de **iPhones novos lacrados e seminovos certificados (Grau A+)**, com estética futurista inspirada em **Apple e Tesla** (paleta preto, dourado e titânio), alta performance, arquitetura escalável e painel executivo de gestão de vendas.

---

## 🚀 Tecnologias Utilizadas

- **Backend:** Python 3.12, Flask, SQLAlchemy ORM, Gunicorn WSGI
- **Frontend:** HTML5, CSS3 Luxury Design System, Glassmorphism, Bootstrap 5, JavaScript
- **Banco de Dados:** SQLite (Desenvolvimento) / PostgreSQL (Produção)
- **Integrações:** Mercado Pago (PIX com QR Code dinâmico + Cartão), WhatsApp Business API
- **Analytics:** Chart.js para dashboards em tempo real
- **Hospedagem:** Preparado para PythonAnywhere

---

## 📁 Estrutura do Projeto

```
xunei-boaz360/
├── app/
│   ├── __init__.py           # Application Factory e inicialização do Flask
│   ├── config.py             # Configurações de ambiente (Dev / Prod)
│   ├── models.py             # Modelos SQLAlchemy (Product, Order, Customer, User, Coupon)
│   ├── routes/
│   │   ├── store.py          # Rotas da loja (Home, Catálogo, Produto, Carrinho, Checkout)
│   │   ├── admin.py          # Rotas administrativas (Dashboard, Produtos, Pedidos, Clientes)
│   │   └── api.py            # Endpoints REST (Carrinho, Cupons, Checkout PIX)
│   ├── static/
│   │   ├── css/
│   │   │   ├── main.css      # Design System Luxury Dark (Apple & Tesla vibes)
│   │   │   └── admin.css     # Estilos do Dashboard Executivo
│   │   └── js/
│   │       ├── store.js      # Lógica de Vitrine, Carrinho LocalStorage e Cupons
│   │       └── admin.js      # Gráficos Chart.js e filtros
│   └── templates/
│       ├── base.html         # Layout base com navbar de vidro e rodapé
│       ├── index.html        # Home cinematográfica (Slide 01)
│       ├── catalog.html      # Catálogo com filtros avançados (Slide 02)
│       ├── product.html      # Detalhes do iPhone com saúde da bateria (Slide 02)
│       ├── cart.html         # Carrinho com cupons (Slide 04)
│       ├── checkout.html     # Checkout transparente com PIX e Cartão (Slide 05)
│       ├── success.html      # Pedido confirmado com QR Code PIX e WhatsApp
│       └── admin/
│           ├── base_admin.html
│           ├── dashboard.html # Dashboard executivo de KPIs (Slide 06)
│           ├── products.html  # Gestão de produtos
│           ├── product_form.html # Cadastro em abas (Slide 07)
│           ├── orders.html    # Gestão de pedidos
│           ├── customers.html # Base de clientes
│           └── reports.html   # Relatórios de vendas
├── database/
│   ├── seed_data.py          # Script de povoamento inicial do banco
│   └── xunei_store.db        # Banco de dados SQLite
├── docs/
│   ├── Proposta_Executiva_Boaz360_Xunei.html # Proposta Comercial em HTML/PDF
│   └── Proposta_Executiva_Boaz360_Xunei.md   # Proposta Comercial em Markdown
├── app.py                    # Entrypoint local
├── wsgi.py                   # Entrypoint para PythonAnywhere / Gunicorn
├── standalone_preview.html   # Demonstração interativa standalone de todas as telas
├── requirements.txt          # Dependências Python
└── README.md
```

---

## ⚡ Como Rodar Localmente

### 1. Instalar as dependências
```bash
pip install -r requirements.txt
```

### 2. Inicializar e popular o banco de dados
```bash
python database/seed_data.py
```

### 3. Iniciar a aplicação
```bash
python app.py
```

Acesse:
- **Loja Virtual:** [http://127.0.0.1:5000](http://127.0.0.1:5000)
- **Painel Administrativo:** [http://127.0.0.1:5000/admin](http://127.0.0.1:5000/admin)
  - **Login:** `admin@boaz360.com`
  - **Senha:** `admin123`
- **Demonstração Standalone:** Basta abrir o arquivo `standalone_preview.html` em qualquer navegador.

---

## ☁️ Deploy no PythonAnywhere

1. Crie uma Web App com **Python 3.12** e **Manual Configuration (WSGI)**.
2. No painel **Code**, configure o `Source code` para o diretório do projeto.
3. Edite o arquivo WSGI do PythonAnywhere para apontar para `wsgi.py`:
   ```python
   import sys
   path = '/home/seu-usuario/xunei-boaz360'
   if path not in sys.path:
       sys.path.append(path)

   from wsgi import application
   ```
4. Recarregue a aplicação no botão **Reload**.

---

## 📄 Proposta Comercial Executiva

A proposta formal da **Boaz360** para o cliente **Xunei** está disponível nos formatos:
- [Proposta_Executiva_Boaz360_Xunei.html](docs/Proposta_Executiva_Boaz360_Xunei.html)
- [Proposta_Executiva_Boaz360_Xunei.md](docs/Proposta_Executiva_Boaz360_Xunei.md)

---

**Boaz360 Soluções Tecnológicas e Gestão Empresarial**  
- 📞 (11) 94595-6609  
- ✉️ contato@boaz360.com  
- 🌐 [www.boaz360.com](https://www.boaz360.com)
