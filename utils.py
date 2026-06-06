def encode_text(image, text):
    # Convert the text to binary
    binary_text = ''.join(format(ord(char), '08b') for char in text)
    binary_text += '00000000'  # End marker
    
    # Get the image data
    width, height = image.size
    pixels = image.load()
    
    # Check if the image can hold the text
    if len(binary_text) > width * height * 3:
        raise ValueError("Text is too large for the image")
    
    # Embed the binary text in the image
    index = 0
    for y in range(height):
        for x in range(width):
            if index < len(binary_text):
                r, g, b = pixels[x, y]
                
                # Modify the least significant bit of each color channel
                if index < len(binary_text):
                    r = (r & ~1) | int(binary_text[index])
                    index += 1
                
                if index < len(binary_text):
                    g = (g & ~1) | int(binary_text[index])
                    index += 1
                
                if index < len(binary_text):
                    b = (b & ~1) | int(binary_text[index])
                    index += 1
                
                pixels[x, y] = (r, g, b)
            else:
                break
    
    return image