import os
from flask import Flask, url_for

app = Flask(__name__, static_folder='static')

# Ensure upload folder exists
upload_folder = os.path.join(app.static_folder, 'uploads')
os.makedirs(upload_folder, exist_ok=True)

# In your upload route handler, save files to the uploads folder
@app.route('/text/encode-result', methods=['POST'])
def encode_result():
    if 'image' in request.files:
        file = request.files['image']
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(upload_folder, filename))
            # Rest of your code...
