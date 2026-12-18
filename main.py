from PIL import Image, ImageEnhance

ASCII_CHARS = " .:-=+*#%@"

def resize_img(image, new_width=100):
    width, height = image.size
    aspect_ratio = height / width
    new_height = round(new_width * aspect_ratio * 0.5)
    return image.resize((new_width, new_height))

def pixels_to_ascii(image):
    pixels = image.getdata()
    scale = len(ASCII_CHARS) - 1
    return "".join(ASCII_CHARS[int(pixel / 255 * scale)] for pixel in pixels)

def main(new_width=100):
    imagepath = input("enter the image path: ").strip().strip('"').strip("'")
    image = Image.open(imagepath).convert("L")

    image = ImageEnhance.Contrast(image).enhance(1.5)

    result = pixels_to_ascii(resize_img(image, new_width))

    ascii_image = "\n".join(
        result[i:(i + new_width)] for i in range(0, len(result), new_width)
    )

    print(ascii_image)

    with open("ascii_image.txt", "w", encoding="utf-8") as f:
        f.write(ascii_image)

if __name__ == "__main__":
    main()
