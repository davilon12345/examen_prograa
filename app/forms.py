from decimal import Decimal

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import (
    BooleanField,
    DateField,
    DecimalField,
    EmailField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional


class LoginForm(FlaskForm):
    username_or_email = StringField(
        "Usuario o correo",
        validators=[DataRequired(), Length(min=3, max=120)],
    )
    password = PasswordField("Contraseña", validators=[DataRequired()])
    remember = BooleanField("Mantener sesión iniciada")
    submit = SubmitField("Iniciar sesión")


class RegisterForm(FlaskForm):
    username = StringField("Usuario", validators=[DataRequired(), Length(min=3, max=80)])
    email = EmailField("Correo electrónico", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField(
        "Contraseña",
        validators=[DataRequired(), Length(min=6, message="Usa al menos 6 caracteres.")],
    )
    confirm_password = PasswordField(
        "Confirmar contraseña",
        validators=[DataRequired(), EqualTo("password", message="Las contraseñas deben coincidir.")],
    )
    submit = SubmitField("Crear cuenta")


class CSVImportForm(FlaskForm):
    csv_file = FileField(
        "Archivo CSV",
        validators=[
            FileRequired("Selecciona un archivo CSV para importar."),
            FileAllowed(["csv"], "Solo se permiten archivos CSV."),
        ],
    )
    replace_existing = BooleanField("Reemplazar ventas existentes")
    submit = SubmitField("Importar CSV")


class SaleForm(FlaskForm):
    sale_date = DateField("Fecha", validators=[DataRequired()])
    product = StringField("Producto", validators=[DataRequired(), Length(max=140)])
    category = StringField("Categoría", validators=[DataRequired(), Length(max=100)])
    quantity = IntegerField("Cantidad", validators=[DataRequired(), NumberRange(min=1)])
    unit_price = DecimalField(
        "Precio unitario",
        places=2,
        validators=[DataRequired(), NumberRange(min=Decimal("0.01"))],
    )
    total_sale = DecimalField(
        "Total de venta",
        places=2,
        validators=[Optional(), NumberRange(min=Decimal("0.01"))],
    )
    payment_method = SelectField(
        "Método de pago",
        choices=[
            ("Tarjeta de crédito", "Tarjeta de crédito"),
            ("Tarjeta de débito", "Tarjeta de débito"),
            ("Efectivo", "Efectivo"),
            ("Transferencia QR", "Transferencia QR"),
            ("Transferencia bancaria", "Transferencia bancaria"),
        ],
        validators=[DataRequired()],
    )
    branch = StringField("Sucursal", validators=[DataRequired(), Length(max=100)])
    submit = SubmitField("Guardar venta")
