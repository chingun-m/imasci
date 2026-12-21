from PIL import Image, ImageEnhance

ASCII_CHARS = ' .\'`^",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$'


def colourful_ascii(imagepath: str) -> None:
    width = 180
    img = Image.open(imagepath).convert("RGB")

    w, h = img.size
    height = max(1, int(h * (width / w) * 0.55))
    img = img.resize((width, height))
    img = ImageEnhance.Color(img).enhance(1.5)       # Boost saturation (1.0 = original)
    img = ImageEnhance.Brightness(img).enhance(1.3)
    for y in range(height):
        row = []
        for x in range(width):
            pixel = img.getpixel((x, y))
            assert isinstance(pixel, tuple)
            r, g, b = pixel

            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            ch = ASCII_CHARS[int(lum / 256 * len(ASCII_CHARS))]
            row.append(f"\x1b[38;2;{r};{g};{b}m{ch}")
        print("".join(row) + "\x1b[0m")


def resize_img(image, new_width=100):
    width, height = image.size
    aspect_ratio = height / width
    new_height = round(new_width * aspect_ratio * 0.5)
    return image.resize((new_width, new_height))

def pixels_to_ascii(image):
    pixels = image.getdata()
    scale = len(ASCII_CHARS) - 1
    return "".join(ASCII_CHARS[int(pixel / 255 * scale)] for pixel in pixels)

def bnw_ascii(imagepath: str):
    new_width = 180
    image = Image.open(imagepath).convert("L")

    image = ImageEnhance.Contrast(image).enhance(1.5)

    result = pixels_to_ascii(resize_img(image, new_width))

    ascii_image = "\n".join(
        result[i:(i + new_width)] for i in range(0, len(result), new_width)
    )

    print(ascii_image)
def main():
    imagepath = input("enter the image path: ").strip().strip('"').strip("'")
    choice = input("(1) black and white \n(2) colourful\n")

    if choice == '1':
        bnw_ascii(imagepath)
    elif choice == '2':
        colourful_ascii(imagepath)

if __name__ == "__main__":
    main()
