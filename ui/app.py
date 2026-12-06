from flask import Flask, render_template, request
import uuid
import time

from core.storage import indexed_data

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    paper = None
    error = None
    backend_time = None
    if request.method == "POST":
        start = time.perf_counter()
        try:
            paper_id = uuid.UUID(request.form.get("paper_id", "").strip()).int
            paper = indexed_data.get(paper_id)
            if paper is None:
                error = "Paper not found"
        except ValueError:
            error = "Invalid UUID"
        backend_time = time.perf_counter() - start
    return render_template("index.html", paper=paper, error=error, backend_time=backend_time)

if __name__ == "__main__":
    app.run(debug=False)