from datetime import datetime
from decimal import Decimal

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class Sale(db.Model):
    __tablename__ = "sales"

    id = db.Column(db.Integer, primary_key=True)
    sale_date = db.Column(db.Date, nullable=False, index=True)
    product = db.Column(db.String(140), nullable=False, index=True)
    category = db.Column(db.String(100), nullable=False, index=True)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_sale = db.Column(db.Numeric(12, 2), nullable=False, index=True)
    payment_method = db.Column(db.String(80), nullable=False, index=True)
    branch = db.Column(db.String(100), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def as_dict(self):
        return {
            "id": self.id,
            "sale_date": self.sale_date.isoformat(),
            "product": self.product,
            "category": self.category,
            "quantity": self.quantity,
            "unit_price": float(self.unit_price or Decimal("0")),
            "total_sale": float(self.total_sale or Decimal("0")),
            "payment_method": self.payment_method,
            "branch": self.branch,
        }

    def __repr__(self):
        return f"<Sale {self.product} {self.total_sale}>"
