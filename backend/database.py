from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey

db = SQLAlchemy()

game_categories = db.Table("game_categories",
    db.Column("idcat", db.Integer, db.ForeignKey("categories.id", ondelete="CASCADE"), primary_key=True),
    db.Column("idgame", db.Integer, db.ForeignKey("games.id", ondelete="CASCADE"), primary_key=True)
)

class Game(db.Model):
    __tablename__ = "games"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    year = db.Column(db.SMALLINT, nullable=False)
    url = db.Column(db.Text, nullable=True)
    img_url=db.Column(db.String(250), nullable=False)

    categories = db.relationship("Category", secondary=game_categories, backref=db.backref("games", lazy="dynamic"))
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "year": self.year,
            "url": self.url,
            "img_url":self.img_url,
            "categories": [c.value for c in self.categories]
        }
        
class Category(db.Model):
    __tablename__ = "categories"
    
    id = db.Column(db.Integer, primary_key=True)
    value = db.Column(db.String(100), unique=True, nullable=False)
    
class User(db.Model):
    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False) # En producción usaremos contraseñas hasheadas

    def to_dict(self):
        return {
            "id":self.id, 
            "username": self.username
        }