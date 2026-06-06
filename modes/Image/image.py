import os
import cv2
import numpy as np
import random
import shutil
from flask import Blueprint, current_app, render_template, url_for, redirect, request, session, flash
from datetime import timedelta
# from flask_wtf import FlaskForm
from werkzeug.utils import secure_filename

image = Blueprint("image", __name__, static_folder="static",
                  template_folder="templates")


@image.route("/encode")
def image_encode():
    if os.path.exists(current_app.config['IMAGE_CACHE_FOLDER']):
        shutil.rmtree(
            current_app.config['IMAGE_CACHE_FOLDER'], ignore_errors=False)
    else:
        print("Not Found")

    if os.path.exists(os.path.join(current_app.config['UPLOAD_IMAGE_FOLDER'], "adjusted_sample.jpg")):
        # print("Found")
        os.remove(os.path.join(
            current_app.config['UPLOAD_IMAGE_FOLDER'], "adjusted_sample.jpg"))
    else:
        print("Not found")

    if os.path.exists(os.path.join(current_app.config['UPLOAD_IMAGE_FOLDER'], "encrypted_image.png")):
        # print("Found")
        os.remove(os.path.join(
            current_app.config['UPLOAD_IMAGE_FOLDER'], "encrypted_image.png"))
    else:
        print("Not found")

    return render_template("encode-image.html")


@image.route("/encode-result", methods=['POST', 'GET'])
def image_encode_result():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No image found')
            # return redirect(request.url)
        file = request.files['image']
        if file.filename == '':
            flash('No selected image')
            # return redirect(request.url)

        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(
                current_app.config['UPLOAD_IMAGE_FOLDER'], filename))
            encryption = True
            encrypt(os.path.join(
                current_app.config['UPLOAD_IMAGE_FOLDER'], filename))
        else:
            encryption = False
        result = request.form
        return render_template("encode-result.html", result=result, file=file, encryption=encryption)


@image.route("/decode")
def image_decode():
    if os.path.exists(os.path.join(current_app.config['UPLOAD_IMAGE_FOLDER'], "decrypted_sample.png")):
        # print("Found")
        os.remove(os.path.join(
            current_app.config['UPLOAD_IMAGE_FOLDER'], "decrypted_sample.png"))
    else:
        print("Not found")

    if os.path.exists(os.path.join(current_app.config['UPLOAD_IMAGE_FOLDER'], "decrypted_secret.png")):
        # print("Found")
        os.remove(os.path.join(
            current_app.config['UPLOAD_IMAGE_FOLDER'], "decrypted_secret.png"))
    else:
        print("Not found")

    return render_template("decode-image.html")


@image.route("/decode-result", methods=['POST', 'GET'])
def image_decode_result():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No image found')
            # return redirect(request.url)
        file = request.files['image']
        if file.filename == '':
            flash('No selected image')
            # return redirect(request.url)

        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(
                current_app.config['UPLOAD_IMAGE_FOLDER'], filename))
            decryption = True
            decrypt(os.path.join(
                current_app.config['UPLOAD_IMAGE_FOLDER'], filename))
        else:
            decryption = False
        result = request.form
        return render_template("decode-result.html", result=result, file=file, decryption=decryption)

# Encryption function


def encrypt(secret_image_path):
    # Read the secret image (provided by user)
    secret_img = cv2.imread(secret_image_path)
    if secret_img is None:
        raise ValueError(f"Could not read secret image: {secret_image_path}")
    
    dimensions = secret_img.shape

    # Generate a random noise cover image (no need for images.jpg file)
    # Creates a natural-looking random image with values 0-255
    cover_img = np.random.randint(0, 256, (dimensions[0], dimensions[1], 3), dtype=np.uint8)
    
    # Save the adjusted cover image
    cv2.imwrite(os.path.join(
        current_app.config['UPLOAD_IMAGE_FOLDER'], "adjusted_sample.jpg"), cover_img)

    # Perform steganography: hide secret_img in cover_img
    for i in range(secret_img.shape[0]):
        for j in range(secret_img.shape[1]):
            for l in range(3):
                # v1 and v2 are 8-bit pixel values
                # of cover and secret images respectively
                v1 = format(cover_img[i][j][l], '08b')
                v2 = format(secret_img[i][j][l], '08b')

                # Taking 4 MSBs of each image
                v3 = v1[:4] + v2[:4]

                cover_img[i][j][l] = int(v3, 2)

    encrypted_path = os.path.join(
        current_app.config['UPLOAD_IMAGE_FOLDER'], "encrypted_image.png")
    cv2.imwrite(encrypted_path, cover_img)
    print(f"Encrypted image saved to: {encrypted_path}")


# Decryption function
def decrypt(image_1):

    # Encrypted image
    img = cv2.imread(image_1)
    if img is None:
        raise ValueError(f"Could not read encrypted image: {image_1}")
    
    width = img.shape[0]
    height = img.shape[1]

    # img1 and img2 are two blank images
    img1 = np.zeros((width, height, 3), np.uint8)
    img2 = np.zeros((width, height, 3), np.uint8)

    for i in range(width):
        for j in range(height):
            for l in range(3):
                v1 = format(img[i][j][l], '08b')
                v2 = v1[:4] + chr(random.randint(0, 1)+48) * 4
                v3 = v1[4:] + chr(random.randint(0, 1)+48) * 4

                # Appending data to img1 and img2
                img1[i][j][l] = int(v2, 2)
                img2[i][j][l] = int(v3, 2)

    # These are two images produced from
    # the encrypted image
    cv2.imwrite(os.path.join(
        current_app.config['UPLOAD_IMAGE_FOLDER'], "decrypted_sample.png"), img1)
    cv2.imwrite(os.path.join(
        current_app.config['UPLOAD_IMAGE_FOLDER'], "decrypted_secret.png"), img2)
