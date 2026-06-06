from flask import Flask, render_template, request, redirect, url_for
import os

app = Flask(__name__)

# Ensure static folder is correctly configured 
print(f"Static folder path: {app.static_folder}")
# Make sure processed folder is inside static
app.config['PROCESSED_FOLDER'] = os.path.join(app.static_folder, 'processed_images')
print(f"Processed folder path: {app.config['PROCESSED_FOLDER']}")

# ...existing routes and functions...

@app.route('/text/encode-result', methods=['POST'])
def text_encode_result():
    if request.method == 'POST':
        # Get the image and text from the form
        image = request.files['image']
        text = request.form['text']
        
        # Save the original image
        filename = secure_filename(image.filename)
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image.save(image_path)
        
        # Encode the text into the image
        img = Image.open(image_path)
        encoded_img = encode_text(img, text)
        
        # Save the encoded image
        output_path = os.path.join(app.config['PROCESSED_FOLDER'], filename)
        encoded_img.save(output_path)
        
        # Return the result template with the processed image
        return render_template('text_encode_result.html', 
                               processed_image='processed_images/' + filename)
    return redirect(url_for('index'))