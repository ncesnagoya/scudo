
from flask import Flask, request, send_from_directory
import os

BASE_PATH = "/home/vagrant/scudo"

app = Flask(__name__)


@app.route("/upload", methods=["POST"])
def upload_file():
    file = request.files["file"]
    save_path = request.form.get("path", ".")
    print(f"[UPLOAD] Saving to: {save_path}")
    os.makedirs(save_path, exist_ok=True)
    file.save(os.path.join(save_path, file.filename))
    return "File Uploaded.\n"


@app.route("/download/<path:filename>", methods=["GET"])
def download_file(filename):
    full_path = os.path.join(BASE_PATH, filename)
    dir_path = os.path.dirname(full_path)
    file_name = os.path.basename(full_path)
    print(f"[DOWNLOAD] Sending file: {full_path}")
    return send_from_directory(directory=dir_path,
                               path=file_name, as_attachment=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
