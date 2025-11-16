from app import create_app, db
from app.models import Product

def test_app_create():
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()

    # health check
    resp = client.get('/')
    assert resp.status_code == 200

def test_product_model():
    app = create_app()
    with app.app_context():
        db.create_all()
        p = Product(nome="Teste", preco=1.0, estoque=5)
        db.session.add(p)
        db.session.commit()
        assert p.id is not None
