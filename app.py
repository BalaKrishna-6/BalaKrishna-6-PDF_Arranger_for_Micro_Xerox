
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from pathlib import Path
import tempfile, os

app = Flask(__name__)
app.secret_key = os.environ.get("PDF_ARRANGER_SECRET", "change-this-local-secret")
from layout import SUPPORTED_RATIOS, page_order, create_imposed_pdf

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        upload = request.files.get("pdf_file")
        if not upload or not upload.filename:
            flash("Please choose a PDF file.")
            return redirect(url_for("index"))
        if Path(upload.filename).suffix.lower() != ".pdf":
            flash("Only PDF files are supported.")
            return redirect(url_for("index"))
        try:
            ratio = int(request.form.get("ratio", "6"))
        except (TypeError, ValueError):
            flash("Choose a valid arrangement ratio.")
            return redirect(url_for("index"))
        if ratio not in SUPPORTED_RATIOS:
            flash("Choose 6:1, 7:1, 8:1, 9:1, or 10:1.")
            return redirect(url_for("index"))
        temp_dir = tempfile.mkdtemp(prefix="pdf_arranger_")
        safe_name = secure_filename(upload.filename) or "input.pdf"
        input_path = os.path.join(temp_dir, safe_name)
        output_path = os.path.join(temp_dir, f"PDF_Arranger_{ratio}_to_1_A4_Duplex.pdf")
        upload.save(input_path)
        try:
            total, out_pages = create_imposed_pdf(input_path, output_path, ratio)
            response = send_file(output_path, as_attachment=True,
                download_name=f"PDF_Arranger_{ratio}_to_1_A4_Duplex.pdf",
                mimetype="application/pdf")
            response.headers["X-Source-Pages"] = str(total)
            response.headers["X-Output-Sides"] = str(out_pages)
            return response
        except Exception as exc:
            flash(f"Could not process this PDF: {exc}")
            return redirect(url_for("index"))
    return render_template("index.html", ratios=SUPPORTED_RATIOS)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
