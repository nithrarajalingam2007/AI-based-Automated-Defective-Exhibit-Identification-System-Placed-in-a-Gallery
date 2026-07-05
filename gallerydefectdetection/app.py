from flask import Flask, render_template, request
from detect import detect_defect
from database import create_table, insert_result
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create uploads folder if not exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Create database table
create_table()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        if "image" not in request.files:
            return "No image selected"

        file = request.files["image"]

        if file.filename == "":
            return "No file selected"

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        # Detect defect
        result = detect_defect(filepath)

        # Save result in database
        insert_result(file.filename, result)

        return render_template("result.html", result=result)

    return render_template("upload.html")

if __name__ == "__main__":
    app.run(debug=True)