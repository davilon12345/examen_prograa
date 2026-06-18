import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pandas as pd
from flask import current_app

from app import db
from app.models import Sale


REQUIRED_COLUMNS = [
    "sale_date",
    "product",
    "category",
    "quantity",
    "unit_price",
    "total_sale",
    "payment_method",
    "branch",
]

COLUMN_ALIASES = {
    "id_venta": "id_sale",
    "id_sale": "id_sale",
    "fecha": "sale_date",
    "sale_date": "sale_date",
    "date": "sale_date",
    "producto": "product",
    "product": "product",
    "categoria": "category",
    "category": "category",
    "cantidad": "quantity",
    "quantity": "quantity",
    "precio_unitario": "unit_price",
    "unit_price": "unit_price",
    "total_venta": "total_sale",
    "total_sale": "total_sale",
    "metodo_pago": "payment_method",
    "payment_method": "payment_method",
    "sucursal": "branch",
    "branch": "branch",
}


def ensure_sample_dataset():
    sample_path = Path(current_app.config["SAMPLE_CSV_PATH"])
    sample_path.parent.mkdir(parents=True, exist_ok=True)

    if sample_path.exists():
        return sample_path

    random.seed(42)
    catalog = [
        ("Granola nórdica", "Abarrotes", Decimal("6.40")),
        ("Arroz orgánico", "Abarrotes", Decimal("5.20")),
        ("Manzanas frescas", "Productos frescos", Decimal("2.80")),
        ("Yogur griego", "Lácteos", Decimal("4.90")),
        ("Pan integral", "Panadería", Decimal("3.60")),
        ("Café frío", "Bebidas", Decimal("4.50")),
        ("Agua con gas", "Bebidas", Decimal("1.80")),
        ("Detergente ecológico", "Cuidado del hogar", Decimal("8.70")),
        ("Jabón de manos", "Cuidado personal", Decimal("3.30")),
        ("Aceite de oliva", "Abarrotes", Decimal("12.50")),
        ("Salmón fresco", "Productos frescos", Decimal("15.90")),
        ("Barra proteica", "Bienestar", Decimal("2.70")),
        ("Té verde", "Bebidas", Decimal("3.10")),
        ("Leche de almendra", "Lácteos", Decimal("4.20")),
        ("Pack de palta", "Productos frescos", Decimal("6.80")),
    ]
    branches = ["Central", "Sucursal Norte", "Mercado Sur", "Plaza Comercial", "Express Aeropuerto"]
    payment_methods = [
        "Tarjeta de crédito",
        "Tarjeta de débito",
        "Efectivo",
        "Transferencia QR",
        "Transferencia bancaria",
    ]
    start = date(2026, 1, 1)

    rows = []
    for index in range(1, 241):
        product, category, price = random.choice(catalog)
        quantity = random.randint(1, 9)
        sale_date = start + timedelta(days=random.randint(0, 165))
        total_sale = price * Decimal(quantity)
        rows.append(
            {
                "id_sale": index,
                "sale_date": sale_date.isoformat(),
                "product": product,
                "category": category,
                "quantity": quantity,
                "unit_price": float(price),
                "total_sale": float(total_sale),
                "payment_method": random.choice(payment_methods),
                "branch": random.choice(branches),
            }
        )

    pd.DataFrame(rows).to_csv(sample_path, index=False)
    return sample_path


def normalize_sales_dataframe(df):
    normalized = df.copy()
    normalized.columns = [
        str(column).strip().lower().replace(" ", "_").replace("-", "_")
        for column in normalized.columns
    ]
    normalized = normalized.rename(
        columns={column: COLUMN_ALIASES.get(column, column) for column in normalized.columns}
    )

    missing = [column for column in REQUIRED_COLUMNS if column not in normalized.columns]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(f"Faltan columnas obligatorias en el CSV: {joined}")

    normalized = normalized[REQUIRED_COLUMNS]
    normalized["sale_date"] = pd.to_datetime(normalized["sale_date"], errors="coerce").dt.date
    normalized["quantity"] = pd.to_numeric(normalized["quantity"], errors="coerce").fillna(0)
    normalized["unit_price"] = pd.to_numeric(normalized["unit_price"], errors="coerce").fillna(0)
    normalized["total_sale"] = pd.to_numeric(normalized["total_sale"], errors="coerce")

    computed_total = normalized["quantity"] * normalized["unit_price"]
    normalized["total_sale"] = normalized["total_sale"].fillna(computed_total)
    normalized["quantity"] = normalized["quantity"].astype(int)

    text_columns = ["product", "category", "payment_method", "branch"]
    for column in text_columns:
        normalized[column] = normalized[column].astype(str).str.strip()

    normalized = normalized.dropna(subset=["sale_date"])
    normalized = normalized[
        (normalized["quantity"] > 0)
        & (normalized["unit_price"] > 0)
        & (normalized["total_sale"] > 0)
    ]

    return normalized


def read_sales_csv(file_path):
    df = pd.read_csv(file_path)
    return normalize_sales_dataframe(df)


def import_sales_dataframe(df, replace_existing=False):
    if replace_existing:
        Sale.query.delete()

    sales = []
    for row in df.to_dict(orient="records"):
        sale = Sale(
            sale_date=row["sale_date"],
            product=row["product"],
            category=row["category"],
            quantity=int(row["quantity"]),
            unit_price=Decimal(str(round(float(row["unit_price"]), 2))),
            total_sale=Decimal(str(round(float(row["total_sale"]), 2))),
            payment_method=row["payment_method"],
            branch=row["branch"],
        )
        sales.append(sale)

    db.session.bulk_save_objects(sales)
    db.session.commit()
    return len(sales)


def import_csv_to_database(file_path, replace_existing=False):
    df = read_sales_csv(file_path)
    return import_sales_dataframe(df, replace_existing=replace_existing)


def import_default_csv_to_database(replace_existing=False):
    sample_path = ensure_sample_dataset()
    return import_csv_to_database(sample_path, replace_existing=replace_existing)


def sales_query_to_dataframe(query=None):
    query = query or Sale.query
    rows = [sale.as_dict() for sale in query.order_by(Sale.sale_date.desc(), Sale.id.desc()).all()]
    if not rows:
        return pd.DataFrame(columns=["id", *REQUIRED_COLUMNS])

    df = pd.DataFrame(rows)
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    df["quantity"] = pd.to_numeric(df["quantity"])
    df["unit_price"] = pd.to_numeric(df["unit_price"])
    df["total_sale"] = pd.to_numeric(df["total_sale"])
    return df


def filter_dataframe(df, filters):
    if df.empty:
        return df

    filtered = df.copy()
    start_date = filters.get("start_date")
    end_date = filters.get("end_date")
    category = filters.get("category")
    payment_method = filters.get("payment_method")
    branch = filters.get("branch")

    if start_date:
        filtered = filtered[filtered["sale_date"] >= pd.to_datetime(start_date)]
    if end_date:
        filtered = filtered[filtered["sale_date"] <= pd.to_datetime(end_date)]
    if category:
        filtered = filtered[filtered["category"] == category]
    if payment_method:
        filtered = filtered[filtered["payment_method"] == payment_method]
    if branch:
        filtered = filtered[filtered["branch"] == branch]

    return filtered


def series_payload(series):
    return {
        "labels": [str(label) for label in series.index.tolist()],
        "values": [round(float(value), 2) for value in series.tolist()],
    }


def empty_payload():
    return {"labels": [], "values": []}


def build_dashboard_payload(filters):
    all_sales = sales_query_to_dataframe()
    filtered = filter_dataframe(all_sales, filters)

    if filtered.empty:
        return {
            "kpis": {
                "total_revenue": 0,
                "total_products": 0,
                "average_sale": 0,
                "top_category": "Sin datos",
            },
            "charts": {
                "revenue_by_category": empty_payload(),
                "revenue_by_branch": empty_payload(),
                "payment_methods": empty_payload(),
                "revenue_trend": empty_payload(),
                "top_products": empty_payload(),
                "category_distribution": empty_payload(),
            },
            "sales_rows": [],
            "filters": build_filter_options(all_sales),
        }

    revenue_by_category = (
        filtered.groupby("category")["total_sale"].sum().sort_values(ascending=False)
    )
    revenue_by_branch = filtered.groupby("branch")["total_sale"].sum().sort_values(ascending=False)
    payment_methods = filtered.groupby("payment_method")["id"].count().sort_values(ascending=False)
    revenue_trend = (
        filtered.assign(sale_date=filtered["sale_date"].dt.strftime("%Y-%m-%d"))
        .groupby("sale_date")["total_sale"]
        .sum()
        .sort_index()
    )
    top_products = (
        filtered.groupby("product")["total_sale"].sum().sort_values(ascending=False).head(10)
    )
    category_distribution = (
        filtered.groupby("category")["quantity"].sum().sort_values(ascending=False)
    )

    total_revenue = filtered["total_sale"].sum()
    top_category = revenue_by_category.index[0] if not revenue_by_category.empty else "Sin datos"

    sales_rows = filtered.sort_values(["sale_date", "id"], ascending=[False, False]).copy()
    sales_rows["sale_date"] = sales_rows["sale_date"].dt.strftime("%Y-%m-%d")

    return {
        "kpis": {
            "total_revenue": round(float(total_revenue), 2),
            "total_products": int(filtered["quantity"].sum()),
            "average_sale": round(float(filtered["total_sale"].mean()), 2),
            "top_category": str(top_category),
        },
        "charts": {
            "revenue_by_category": series_payload(revenue_by_category),
            "revenue_by_branch": series_payload(revenue_by_branch),
            "payment_methods": series_payload(payment_methods),
            "revenue_trend": series_payload(revenue_trend),
            "top_products": series_payload(top_products),
            "category_distribution": series_payload(category_distribution),
        },
        "sales_rows": sales_rows[
            [
                "id",
                "sale_date",
                "product",
                "category",
                "quantity",
                "unit_price",
                "total_sale",
                "payment_method",
                "branch",
            ]
        ].to_dict(orient="records"),
        "filters": build_filter_options(all_sales),
    }


def build_filter_options(df):
    if df.empty:
        return {"categories": [], "payment_methods": [], "branches": [], "min_date": "", "max_date": ""}

    return {
        "categories": sorted(df["category"].dropna().unique().tolist()),
        "payment_methods": sorted(df["payment_method"].dropna().unique().tolist()),
        "branches": sorted(df["branch"].dropna().unique().tolist()),
        "min_date": df["sale_date"].min().strftime("%Y-%m-%d"),
        "max_date": df["sale_date"].max().strftime("%Y-%m-%d"),
    }
