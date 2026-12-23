import time, subprocess, sys
from PIL import Image, ImageEnhance

ASCII_CHARS = ' .\'`^",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$'

def boost_rgb(r: int, g: int, b: int, gain: float = 1.6, floor: int = 24, sat: float = 1.25):
    # Push values up so shadows stay readable on a dark terminal
    r = min(255, int(r * gain) + floor)
    g = min(255, int(g * gain) + floor)
    b = min(255, int(b * gain) + floor)

    # Optional saturation boost around luma so colors don't wash out to gray
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    r = max(0, min(255, int(luma + (r - luma) * sat)))
    g = max(0, min(255, int(luma + (g - luma) * sat)))
    b = max(0, min(255, int(luma + (b - luma) * sat)))
    return r, g, b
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

def video_to_ascii(video_path: str, cols: int = 120, fps: int = 20, ramp: str = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"):
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height",
            "-of", "csv=p=0:s=x",
            video_path,
        ],
        capture_output=True, text=True, check=True,
    )
    src_w, src_h = map(int, probe.stdout.strip().split("x"))
    rows = max(1, round((src_h / src_w) * cols * 0.5))
    frame_bytes = cols * rows * 3

    cmd = [
        "ffmpeg", "-v", "error",
        "-i", video_path,
        "-vf", f"fps={fps},scale={cols}:{rows}",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)

    frame_time = 1.0 / fps
    start = time.perf_counter()
    idx = 0

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    stdout = proc.stdout
    if stdout is None:
        proc.wait()
        raise RuntimeError("Failed to open ffmpeg stdout pipe")

    frame_time = 1.0 / fps
    start = time.perf_counter()
    idx = 0

    try:
        while True:
            buf = stdout.read(frame_bytes)
            if len(buf) < frame_bytes:
                break

            lines = []
            for y in range(rows):
                row_start = y * cols * 3
                chars = []
                for x in range(cols):
                    i = row_start + x * 3
                    r, g, b = boost_rgb(buf[i], buf[i + 1], buf[i + 2], gain=1.7, floor=20, sat=1.3)
                    luma = 0.299 * r + 0.587 * g + 0.114 * b
                    ch = ramp[int((luma / 255) * (len(ramp) - 1))]
                    chars.append(f"\033[38;2;{r};{g};{b}m{ch}")
                lines.append("".join(chars) + "\033[0m")

            print("\033[H" + "\n".join(lines), end="", flush=True)

            idx += 1
            sleep_for = (start + idx * frame_time) - time.perf_counter()
            if sleep_for > 0:
                time.sleep(sleep_for)
    finally:
        stdout.close()
        proc.wait()

def main():
    imagepath = input("enter the image or video path: ").strip().strip('"').strip("'")
    choice = input("(1) black and white \n(2) colourful\n(3) video")

    if choice == '1':
        bnw_ascii(imagepath)
    elif choice == '2':
        colourful_ascii(imagepath)
    elif choice == '3':
        video_to_ascii(imagepath, cols = 120, fps = 20)
if __name__ == "__main__":
    main()
