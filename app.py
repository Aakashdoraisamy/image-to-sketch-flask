from flask import Flask, render_template, request, redirect, url_for
import cv2
import os
from datetime import datetime

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
OUTPUT_FOLDER = 'static/output' 

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

def convert_to_sketch(image_path):
    """Convert the input image to a pencil sketch."""
    image = cv2.imread(image_path)

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    inverted = 255 - gray

    blurred = cv2.GaussianBlur(inverted, (21, 21), 0)

    inverted_blur = 255 - blurred

    sketch = cv2.divide(gray, inverted_blur, scale=256.0)

    sketch_filename = f"sketch_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
    sketch_path = os.path.join(app.config['OUTPUT_FOLDER'], sketch_filename)
    cv2.imwrite(sketch_path, sketch)

    return sketch_filename


@app.route('/')
def home():
    """Render the home upload page."""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_image():
    """Handle image upload and conversion."""
    if 'image' not in request.files:
        return redirect('/')
    file = request.files['image']
    if file.filename == '':
        return redirect('/')
    if file:
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(image_path)

        sketch_filename = convert_to_sketch(image_path)

        return render_template(
            'result.html',
            original_image=file.filename,
            sketch_image=sketch_filename
        )


if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    app.run(debug=True)
