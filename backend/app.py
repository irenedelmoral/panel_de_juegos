
from pathlib import Path
import os

from flask import Flask, request, jsonify
from flask_cors import CORS
from sqlalchemy import create_engine
from sqlalchemy_utils import database_exists, create_database

from database import db, Game, Category, User
from parser import Parser
from helpers.populate import populate


parser = Parser()
args = parser.parse()

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = args.URI
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

engine = create_engine(args.URI)

if not database_exists(engine.url):
    create_database(engine.url)


with app.app_context():
    if args.RESET:
        db.drop_all()
    db.create_all()

    if args.RESET:
        populate(db.session, Path(args.PATH))

    if not User.query.filter_by(username="admin").first():
        db.session.add(
            User(username="admin", password="admin")
        )
        db.session.commit()

TOKEN_ACTUAL = ""

def esta_autenticado(req):
    token_recibido = req.headers.get("Authorization")
    return TOKEN_ACTUAL != "" and token_recibido == TOKEN_ACTUAL

@app.route("/login", methods=["POST"])
def login():
    global TOKEN_ACTUAL

    datos = request.json or {}

    usuario = User.query.filter_by(
        username=datos.get("username"),
        password=datos.get("password"),
    ).first()

    if usuario is not None and usuario.username == "admin":
        TOKEN_ACTUAL = f"token-secreto-{usuario.id}"
        return jsonify({"token": TOKEN_ACTUAL}), 200

    return jsonify({"error": "Credenciales incorrectas"}), 401

@app.route("/categories", methods=["GET"])
def get_categories():
    categories = Category.query.all()
    return jsonify([c.value for c in categories]), 200

@app.route("/games", methods=["GET"])
def get_games():
    games = Game.query.all()
    return jsonify([g.to_dict() for g in games]), 200

@app.route("/games", methods=["POST"])
def post_game():
    if not esta_autenticado(request):
        return jsonify({"error": "No autorizado"}), 401

    try:
        datos = request.json or {}

        nuevo = Game(
            title=datos["title"],
            description=datos["description"],
            year=datos["year"],
            url=datos.get("url"),
            img_url=datos["img_url"],
        )

        for nombre_categoria in datos.get("categories", []):
            categoria = Category.query.filter_by(
                value=nombre_categoria
            ).first()

            if categoria is None:
                categoria = Category(value=nombre_categoria)
                db.session.add(categoria)

            nuevo.categories.append(categoria)

        db.session.add(nuevo)
        db.session.commit()

        return jsonify(nuevo.to_dict()), 201

    except (KeyError, TypeError, ValueError) as e:
        db.session.rollback()
        return jsonify({
            "error": "Datos del juego no válidos",
            "detalle": str(e),
        }), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "error": "Error al crear el juego",
            "detalle": str(e),
        }), 500


@app.route("/games/<int:id>", methods=["PUT"])
def put_game(id):
    if not esta_autenticado(request):
        return jsonify({"error": "No autorizado"}), 401

    game = db.session.get(Game, id)

    if game is None:
        return jsonify({"error": "Juego"}), 404

    datos = request.json or {}

    try:
        game.title = datos.get("title", game.title)
        game.description = datos.get(
            "description", game.description
        )
        game.year = datos.get("year", game.year)
        game.url = datos.get("url", game.url)
        game.img_url = datos.get("img_url", game.img_url)

        if "categories" in datos:
            nuevas_categorias = []

            for nombre_categoria in datos["categories"]:
                categoria = Category.query.filter_by(
                    value=nombre_categoria
                ).first()

                if categoria is None:
                    categoria = Category(value=nombre_categoria)
                    db.session.add(categoria)

                nuevas_categorias.append(categoria)

            game.categories = nuevas_categorias

        db.session.commit()
        return jsonify(game.to_dict()), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "error": "Error al actualizar el juego",
            "detalle": str(e),
        }), 500


@app.route("/games/<int:id>", methods=["DELETE"])
def delete_game(id):
    if not esta_autenticado(request):
        return jsonify({"error": "No autorizado"}), 401

    game = db.session.get(Game, id)

    if game is None:
        return jsonify({"error": "Juego no encontrado"}), 404

    try:
        categorias_asociadas = list(game.categories)

        db.session.delete(game)
        db.session.flush()

        # Delete categories that are no longer associated with games.
        for categoria in categorias_asociadas:
            if not categoria.games.first():
                db.session.delete(categoria)

        db.session.commit()

        return jsonify({"mensaje": "Juego eliminado"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "error": "Error al eliminar el juego",
            "detalle": str(e),
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
