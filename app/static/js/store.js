/**
 * BOAZ360 & XUNEI - STOREFRONT JAVASCRIPT CORE
 */

const StoreCart = {
    KEY: 'xunei_boaz360_cart',

    getItems() {
        try {
            return JSON.parse(localStorage.getItem(this.KEY)) || [];
        } catch (e) {
            return [];
        }
    },

    saveItems(items) {
        localStorage.setItem(this.KEY, JSON.stringify(items));
        this.updateBadge();
    },

    addItem(productId, quantity = 1, options = {}) {
        let items = this.getItems();
        let existing = items.find(i => i.id === productId);
        if (existing) {
            existing.quantity += quantity;
        } else {
            items.push({ id: productId, quantity: quantity, ...options });
        }
        this.saveItems(items);
        this.showToast('Produto adicionado ao carrinho!');
    },

    removeItem(productId) {
        let items = this.getItems().filter(i => i.id !== productId);
        this.saveItems(items);
    },

    updateQuantity(productId, quantity) {
        let items = this.getItems();
        let item = items.find(i => i.id === productId);
        if (item) {
            item.quantity = Math.max(1, quantity);
            this.saveItems(items);
        }
    },

    clear() {
        localStorage.removeItem(this.KEY);
        this.updateBadge();
    },

    getCount() {
        return this.getItems().reduce((acc, i) => acc + (i.quantity || 1), 0);
    },

    updateBadge() {
        const badge = document.getElementById('cart-badge-count');
        if (badge) {
            const count = this.getCount();
            badge.innerText = count;
            badge.style.display = count > 0 ? 'inline-block' : 'none';
        }
    },

    showToast(message, type = 'success') {
        let toast = document.getElementById('luxury-toast');
        if (!toast) {
            toast = document.createElement('div');
            toast.id = 'luxury-toast';
            toast.style.position = 'fixed';
            toast.style.bottom = '24px';
            toast.style.right = '24px';
            toast.style.background = 'rgba(14, 16, 22, 0.95)';
            toast.style.border = '1px solid #d4af37';
            toast.style.color = '#fff';
            toast.style.padding = '14px 24px';
            toast.style.borderRadius = '10px';
            toast.style.boxShadow = '0 10px 30px rgba(0,0,0,0.8)';
            toast.style.zIndex = '9999';
            toast.style.transition = '0.3s ease';
            document.body.appendChild(toast);
        }
        toast.innerHTML = `<span style="color:#d4af37; margin-right:8px;">✦</span> ${message}`;
        toast.style.opacity = '1';
        toast.style.transform = 'translateY(0)';
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(20px)';
        }, 3000);
    }
};

// Initialize Badge
document.addEventListener('DOMContentLoaded', () => {
    StoreCart.updateBadge();
    
    // Quick Add Buttons
    document.querySelectorAll('.btn-add-cart').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const id = parseInt(btn.dataset.id);
            StoreCart.addItem(id, 1);
        });
    });
});

// Cart Page Logic
async function loadCartPage() {
    const container = document.getElementById('cart-items-container');
    if (!container) return;

    const items = StoreCart.getItems();
    if (items.length === 0) {
        container.innerHTML = `
            <div style="text-align:center; padding: 60px 20px;">
                <h3 style="color:#fff; margin-bottom:12px;">Seu carrinho está vazio</h3>
                <p style="color:#94a3b8; margin-bottom:24px;">Explore nossa coleção exclusiva de iPhones e escolha o seu modelo ideal.</p>
                <a href="/catalogo" class="btn-gold">Explorar Catálogo</a>
            </div>
        `;
        document.getElementById('cart-summary-box').style.display = 'none';
        return;
    }

    try {
        const response = await fetch('/api/cart/items', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ items: items })
        });
        const data = await response.json();

        let html = '';
        data.items.forEach(item => {
            html += `
                <div class="cart-item-row" style="display:flex; align-items:center; gap:20px; padding:20px 0; border-bottom:1px solid rgba(255,255,255,0.08);">
                    <img src="${item.image_url}" alt="${item.name}" style="width:80px; height:80px; object-fit:contain; background:rgba(255,255,255,0.03); border-radius:8px; padding:6px;">
                    <div style="flex:1;">
                        <h4 style="color:#fff; font-size:1.05rem; margin-bottom:4px;">${item.name}</h4>
                        <div style="display:flex; gap:10px; font-size:0.8rem; color:#94a3b8;">
                            <span>${item.storage}</span>
                            <span>•</span>
                            <span>${item.color}</span>
                            <span>•</span>
                            <span style="color:#d4af37;">${item.condition}</span>
                        </div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:1.1rem; font-weight:700; color:#fff;">${item.item_total_formatted}</div>
                        <div style="font-size:0.75rem; color:#94a3b8;">${item.unit_price_formatted} un.</div>
                    </div>
                    <div style="display:flex; align-items:center; gap:8px; background:rgba(255,255,255,0.05); padding:4px 10px; border-radius:6px;">
                        <button onclick="changeQty(${item.id}, ${item.quantity - 1})" style="background:none; border:none; color:#fff; cursor:pointer; font-weight:bold;">-</button>
                        <span style="color:#fff; font-weight:600; min-width:20px; text-align:center;">${item.quantity}</span>
                        <button onclick="changeQty(${item.id}, ${item.quantity + 1})" style="background:none; border:none; color:#fff; cursor:pointer; font-weight:bold;">+</button>
                    </div>
                    <button onclick="deleteItem(${item.id})" style="background:none; border:none; color:#e74c3c; cursor:pointer; padding:6px;" title="Remover">✕</button>
                </div>
            `;
        });

        container.innerHTML = html;
        document.getElementById('cart-subtotal-val').innerText = data.subtotal_formatted;
        document.getElementById('cart-total-val').innerText = data.total_formatted;
        document.getElementById('cart-summary-box').style.display = 'block';

    } catch (e) {
        console.error("Erro ao carregar carrinho:", e);
    }
}

function changeQty(id, qty) {
    if (qty <= 0) {
        StoreCart.removeItem(id);
    } else {
        StoreCart.updateQuantity(id, qty);
    }
    loadCartPage();
}

function deleteItem(id) {
    StoreCart.removeItem(id);
    loadCartPage();
}

// Apply Coupon Function
async function applyCoupon() {
    const input = document.getElementById('coupon-input');
    const code = input ? input.value.trim() : '';
    const feedback = document.getElementById('coupon-feedback');
    
    if (!code) {
        feedback.innerText = 'Digite um código válido.';
        feedback.style.color = '#e74c3c';
        return;
    }

    try {
        const items = StoreCart.getItems();
        const cartRes = await fetch('/api/cart/items', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ items: items })
        });
        const cartData = await cartRes.json();

        const res = await fetch('/api/coupon/validate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code: code, subtotal: cartData.subtotal })
        });
        const data = await res.json();

        if (data.valid) {
            feedback.innerText = `✓ ${data.message} (${data.discount_formatted} de desconto)`;
            feedback.style.color = '#2ecc71';
            document.getElementById('cart-discount-row').style.display = 'flex';
            document.getElementById('cart-discount-val').innerText = `- ${data.discount_formatted}`;
            document.getElementById('cart-total-val').innerText = data.new_total_formatted;
            sessionStorage.setItem('applied_coupon', code);
        } else {
            feedback.innerText = `✗ ${data.message}`;
            feedback.style.color = '#e74c3c';
        }
    } catch (err) {
        console.error(err);
    }
}
