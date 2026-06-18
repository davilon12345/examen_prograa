from decimal import Decimal

from flask import flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.dashboard import dashboard_bp
from app.data.services import build_dashboard_payload
from app.forms import SaleForm
from app.models import Sale, User


def request_filters():
    return {
        "start_date": request.args.get("start_date") or "",
        "end_date": request.args.get("end_date") or "",
        "category": request.args.get("category") or "",
        "payment_method": request.args.get("payment_method") or "",
        "branch": request.args.get("branch") or "",
    }


@dashboard_bp.route("/dashboard")
@login_required
def index():
    filters = request_filters()
    payload = build_dashboard_payload(filters)
    return render_template(
        "dashboard.html",
        title="Panel principal",
        active_page="dashboard",
        payload=payload,
        current_filters=filters,
    )


@dashboard_bp.route("/analytics")
@login_required
def analytics():
    return redirect(url_for("dashboard.index", **request_filters()) + "#analytics")


@dashboard_bp.route("/sales")
@login_required
def sales():
    records = Sale.query.order_by(Sale.sale_date.desc(), Sale.id.desc()).all()
    return render_template(
        "sales.html",
        title="Ventas",
        active_page="sales",
        sales=records,
        form=None,
    )


@dashboard_bp.route("/sales/new", methods=["GET", "POST"])
@login_required
def create_sale():
    form = SaleForm()
    if form.validate_on_submit():
        total = form.total_sale.data or (form.unit_price.data * Decimal(form.quantity.data))
        sale = Sale(
            sale_date=form.sale_date.data,
            product=form.product.data.strip(),
            category=form.category.data.strip(),
            quantity=form.quantity.data,
            unit_price=form.unit_price.data,
            total_sale=total,
            payment_method=form.payment_method.data,
            branch=form.branch.data.strip(),
        )
        db.session.add(sale)
        db.session.commit()
        flash("Venta creada correctamente.", "success")
        return redirect(url_for("dashboard.sales"))

    return render_template(
        "sales.html",
        title="Nueva venta",
        active_page="sales",
        sales=Sale.query.order_by(Sale.sale_date.desc(), Sale.id.desc()).all(),
        form=form,
        form_mode="create",
    )


@dashboard_bp.route("/sales/<int:sale_id>/edit", methods=["GET", "POST"])
@login_required
def edit_sale(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    form = SaleForm(obj=sale)

    if form.validate_on_submit():
        sale.sale_date = form.sale_date.data
        sale.product = form.product.data.strip()
        sale.category = form.category.data.strip()
        sale.quantity = form.quantity.data
        sale.unit_price = form.unit_price.data
        sale.total_sale = form.total_sale.data or (form.unit_price.data * Decimal(form.quantity.data))
        sale.payment_method = form.payment_method.data
        sale.branch = form.branch.data.strip()
        db.session.commit()
        flash("Venta actualizada correctamente.", "success")
        return redirect(url_for("dashboard.sales"))

    return render_template(
        "sales.html",
        title="Editar venta",
        active_page="sales",
        sales=Sale.query.order_by(Sale.sale_date.desc(), Sale.id.desc()).all(),
        form=form,
        form_mode="edit",
        sale=sale,
    )


@dashboard_bp.route("/sales/<int:sale_id>/delete", methods=["POST"])
@login_required
def delete_sale(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    db.session.delete(sale)
    db.session.commit()
    flash("Venta eliminada correctamente.", "info")
    return redirect(url_for("dashboard.sales"))


@dashboard_bp.route("/users")
@login_required
def users():
    registered_users = User.query.order_by(User.created_at.desc()).all()
    return render_template(
        "sales.html",
        title="Usuarios",
        active_page="users",
        sales=Sale.query.order_by(Sale.sale_date.desc(), Sale.id.desc()).limit(0).all(),
        users=registered_users,
        form=None,
        users_view=True,
    )
