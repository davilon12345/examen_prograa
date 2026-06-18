from pathlib import Path

from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import login_required
from werkzeug.utils import secure_filename

from app.data import data_bp
from app.data.services import ensure_sample_dataset, import_csv_to_database, import_default_csv_to_database
from app.forms import CSVImportForm


@data_bp.route("/import-csv", methods=["GET", "POST"])
@login_required
def import_csv():
    form = CSVImportForm()

    if form.validate_on_submit():
        upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
        upload_dir.mkdir(parents=True, exist_ok=True)

        uploaded_file = form.csv_file.data
        filename = secure_filename(uploaded_file.filename)
        saved_path = upload_dir / filename
        uploaded_file.save(saved_path)

        try:
            imported_rows = import_csv_to_database(
                saved_path,
                replace_existing=form.replace_existing.data,
            )
            flash(f"{imported_rows} registros de ventas importados correctamente.", "success")
            return redirect(url_for("dashboard.sales"))
        except ValueError as exc:
            flash(str(exc), "danger")

    sample_path = ensure_sample_dataset()
    return render_template(
        "import_csv.html",
        title="Importar CSV",
        active_page="import",
        form=form,
        sample_path=sample_path,
    )


@data_bp.route("/import-csv/sample", methods=["POST"])
@login_required
def import_sample_csv():
    replace_existing = request.form.get("replace_existing") == "1"
    try:
        imported_rows = import_default_csv_to_database(replace_existing=replace_existing)
        flash(f"Conjunto de datos de ejemplo importado correctamente: {imported_rows} filas.", "success")
    except ValueError as exc:
        flash(str(exc), "danger")

    return redirect(url_for("dashboard.index"))
