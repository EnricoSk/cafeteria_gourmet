from flask import Blueprint, render_template, current_app, request, redirect, url_for, flash, session, jsonify
from app import db
from app.models import Product, User, Order, OrderItem, Payment
from app.forms import RegisterForm, LoginForm, ProductForm
from app.utils import hash_password, verify_password
from datetime import datetime

bp = Blueprint('main', __name__)

# ---------------- Home / Cardápio ----------------
@bp.route('/')
def index():
    produtos = Product.query.all()
    return render_template('index.html', produtos=produtos)

@bp.route('/produto/<int:id>')
def produto_detail(id):
    p = Product.query.get_or_404(id)
    return render_template('produto.html', produto=p)

# ---------------- Auth ----------------
@bp.route('/register', methods=['GET','POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("Email já cadastrado.", "warning")
            return redirect(url_for('main.register'))
        u = User(nome=form.nome.data, email=form.email.data, senha_hash=hash_password(form.senha.data))
        db.session.add(u)
        db.session.commit()
        flash("Cadastro realizado. Faça login.", "success")
        return redirect(url_for('main.login'))
    return render_template('auth/register.html', form=form)

@bp.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        u = User.query.filter_by(email=form.email.data).first()
        if u and verify_password(u.senha_hash, form.senha.data):
            session['user_id'] = u.id
            session['user_name'] = u.nome
            flash("Logado com sucesso.", "success")
            return redirect(url_for('main.index'))
        flash("Credenciais inválidas.", "danger")
    return render_template('auth/login.html', form=form)

@bp.route('/logout')
def logout():
    session.clear()
    flash("Desconectado.", "info")
    return redirect(url_for('main.index'))

# ---------------- Carrinho ----------------
@bp.route('/carrinho/add/<int:prod_id>')
def add_carrinho(prod_id):
    p = Product.query.get_or_404(prod_id)
    cart = session.get('cart', {})
    if str(prod_id) in cart:
        cart[str(prod_id)]['qtd'] += 1
    else:
        cart[str(prod_id)] = {'nome': p.nome, 'preco': float(p.preco), 'qtd': 1}
    session['cart'] = cart
    flash(f"Adicionado {p.nome} ao carrinho.", "success")
    return redirect(url_for('main.index'))

@bp.route('/carrinho')
def carrinho():
    cart = session.get('cart', {})
    total = sum(item['preco']*item['qtd'] for item in cart.values())
    return render_template('carrinho.html', cart=cart, total=total)

@bp.route('/carrinho/remove/<int:prod_id>')
def remove_carrinho(prod_id):
    cart = session.get('cart', {})
    cart.pop(str(prod_id), None)
    session['cart'] = cart
    return redirect(url_for('main.carrinho'))

# ---------------- Checkout ----------------
@bp.route('/checkout', methods=['GET','POST'])
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash("Carrinho vazio.", "warning")
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        total = sum(item['preco']*item['qtd'] for item in cart.values())

        order = Order(cliente_nome=nome, cliente_email=email, total=total, status="EM_PREPARO")
        db.session.add(order)
        db.session.flush()  # obtém id antes do commit

        for pid, item in cart.items():
            oi = OrderItem(order_id=order.id, product_id=int(pid), quantidade=item['qtd'], preco_unitario=item['preco'])
            # reduzir estoque
            prod = Product.query.get(int(pid))
            if prod:
                prod.estoque = max(prod.estoque - item['qtd'], 0)
            db.session.add(oi)

        payment = Payment(order_id=order.id, metodo="SIMULADO", status_pagamento="PAGAMENTO_CONFIRMADO", data_pagamento=datetime.utcnow(), valor=order.total)
        db.session.add(payment)

        db.session.commit()
        session['cart'] = {}
        flash("Pedido realizado com sucesso!", "success")
        return redirect(url_for('main.pedido_confirmado', order_id=order.id))

    total = sum(item['preco']*item['qtd'] for item in cart.values())
    return render_template('checkout.html', cart=cart, total=total)

@bp.route('/pedido/<int:order_id>/confirmado')
def pedido_confirmado(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('pedido_confirmado.html', order=order)

# ---------------- Admin (produtos & pedidos) ----------------
@bp.route('/admin/produtos', methods=['GET','POST'])
def admin_produtos():
    form = ProductForm()
    if form.validate_on_submit():
        p = Product(nome=form.nome.data, descricao=form.descricao.data, preco=form.preco.data, estoque=form.estoque.data, categoria=form.categoria.data)
        db.session.add(p)
        db.session.commit()
        flash("Produto cadastrado.", "success")
        return redirect(url_for('main.admin_produtos'))

    produtos = Product.query.all()
    return render_template('admin/produtos.html', produtos=produtos, form=form)

@bp.route('/admin/produtos/delete/<int:id>', methods=['POST'])
def admin_delete_produto(id):
    p = Product.query.get_or_404(id)
    db.session.delete(p)
    db.session.commit()
    flash("Produto removido.", "info")
    return redirect(url_for('main.admin_produtos'))

@bp.route('/admin/pedidos')
def admin_pedidos():
    pedidos = Order.query.order_by(Order.data_pedido.desc()).all()
    return render_template('admin/pedidos.html', pedidos=pedidos)

@bp.route('/admin/pedido/update_status/<int:id>', methods=['POST'])
def update_pedido_status(id):
    novo = request.form.get('status')
    p = Order.query.get_or_404(id)
    p.status = novo
    db.session.commit()
    flash("Status atualizado.", "success")
    return redirect(url_for('main.admin_pedidos'))
