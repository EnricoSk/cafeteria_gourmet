from app import create_app, db
from app.models import Product, User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    # Seed produtos
    produtos = [
        Product(nome="Expresso Tradicional", descricao="Dose única 30ml", preco=6.50, estoque=50, categoria="Café"),
        Product(nome="Cappuccino", descricao="Café com leite e espuma", preco=9.00, estoque=40, categoria="Café"),
        Product(nome="Café Gelado", descricao="Bebida gelada com gelo", preco=8.00, estoque=30, categoria="Frio"),
        Product(nome="Pão de Queijo", descricao="Fofinho e quente", preco=4.50, estoque=100, categoria="Salgado")
    ]
    db.session.add_all(produtos)

    # Usuário admin de teste
    admin = User(nome="admin", email="admin@cafeteria.com", senha_hash=generate_password_hash("admin123"))
    db.session.add(admin)

    db.session.commit()
    print("Banco criado e seed inserido.")
