
from flask import Flask, request
import os

BASE_PATH = "/home/vagrant/scudo/suppliers_repo"

app = Flask(__name__)


@app.route('/upload', methods=['POST'])
def upload_layout():
    file = request.files['file']
    save_path = request.form.get("path", ".")
    print(f"Saving to: {save_path}")
    os.makedirs(save_path, exist_ok=True)
    file.save(os.path.join(save_path, file.filename))
    return "File Uploaded."


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
