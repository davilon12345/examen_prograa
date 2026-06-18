from app import create_app, db
from app.data.services import ensure_sample_dataset, import_default_csv_to_database
from app.models import Sale, User


app = create_app()


@app.cli.command("bootstrap-db")
def bootstrap_db_command():
    """Crea las tablas e importa el CSV de ejemplo cuando sea necesario."""
    bootstrap_database()
    print("Base de datos lista.")


def bootstrap_database():
    """Crea tablas, usuario administrador y ventas de ejemplo."""
    with app.app_context():
        db.create_all()
        ensure_default_admin()
        ensure_sample_dataset()

        if Sale.query.count() == 0:
            import_default_csv_to_database(replace_existing=False)

        app.config["DATABASE_BOOTSTRAPPED"] = True


def ensure_default_admin():
    admin = User.query.filter_by(username="admin").first()

    if admin is None:
        admin = User(username="admin", email="admin@analisisventas.local")
        db.session.add(admin)
    else:
        admin.email = "admin@analisisventas.local"

    admin.set_password("123456")
    db.session.commit()


@app.before_request
def ensure_database_ready():
    if not app.config.get("DATABASE_BOOTSTRAPPED"):
        bootstrap_database()


if __name__ == "__main__":
    bootstrap_database()
    app.run(debug=True)
