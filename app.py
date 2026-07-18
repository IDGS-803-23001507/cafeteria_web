from flask import Flask, jsonify, request, abort
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@127.0.0.1:3307/cafeteria'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "stock": self.stock
        }


with app.app_context():
    db.create_all()

@app.route('/api/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    return jsonify([product.to_dict() for product in products]), 200

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get(product_id)

    if product is None:
        abort(404, description="Producto no encontrado.")

    return jsonify(product.to_dict()), 200


@app.route('/api/products', methods=['POST'])
def create_product():

    if not request.json or 'name' not in request.json:
        abort(400, description="El campo 'name' es obligatorio.")

    product = Product(
        name=request.json['name'],
        description=request.json.get('description', ''),
        price=float(request.json.get('price', 0)),
        stock=int(request.json.get('stock', 0))
    )

    db.session.add(product)
    db.session.commit()

    return jsonify(product.to_dict()), 201


@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):

    product = Product.query.get(product_id)

    if product is None:
        abort(404, description="Producto no encontrado.")

    if not request.json:
        abort(400, description="Petición inválida.")

    product.name = request.json.get('name', product.name)
    product.description = request.json.get('description', product.description)
    product.price = float(request.json.get('price', product.price))
    product.stock = int(request.json.get('stock', product.stock))

    db.session.commit()

    return jsonify(product.to_dict()), 200


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):

    product = Product.query.get(product_id)

    if product is None:
        abort(404, description="Producto no encontrado.")

    db.session.delete(product)
    db.session.commit()

    return jsonify({
        "result": True,
        "message": "Producto eliminado correctamente."
    }), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": error.description
    }), 404


@app.errorhandler(400)
def bad_request(error):
    return jsonify({
        "error": error.description
    }), 400


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({
        "error": "Error interno del servidor."
    }), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)