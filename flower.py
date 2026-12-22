import sys
import time
import numpy as np


PHRASES = [
    "I love you", "Te amo", "Je t'aime",
    "Ich liebe dich", "Ti amo", "Eu te amo", "Я тебя люблю",
    "Seni seviyorum", "Ik hou van jou", "Jag älskar dig", "Te iubesc"
]
TEXT_STREAM = " @ ".join(PHRASES) + " @ "

W, H = 100, 48
cx, base_y = W // 2, H - 3

#Precompute 3D Rose Head Vertices (Paul Nylander's 3D Rose Surface)
u = np.linspace(0, 1, 95)
theta = np.linspace(-2 * np.pi, 13 * np.pi, 480)
U, THETA = np.meshgrid(u, theta)
u_f, th_f = U.flatten(), THETA.flatten()

x_mod = 1 - 0.5 * ((1.25 * (1 - np.mod(3.6 * th_f, 2 * np.pi) / np.pi)) ** 2 - 0.25) ** 2
phi = (np.pi / 2) * np.exp(-th_f / (8 * np.pi))
y_curl = 1.95653 * (u_f ** 2) * ((1.27689 * u_f - 1) ** 2) * np.sin(phi)
r = x_mod * (u_f * np.sin(phi) + y_curl * np.cos(phi))
h = x_mod * (u_f * np.cos(phi) - y_curl * np.sin(phi))

#Base 3D coordinates of the flower head (centered at origin)
rose_x0 = r * np.sin(th_f)
rose_y0 = h - 0.35
rose_z0 = r * np.cos(th_f)

# Precompute 3D lighting colors for each rose vertex
light = np.clip((h + 0.4) * 0.65 + u_f * 0.5, 0.18, 1.0)
rose_r = np.clip(90 + light * 165, 0, 255).astype(np.uint8)
rose_g = np.clip((light ** 2.1) * 110, 0, 255).astype(np.uint8)
rose_b = np.clip(25 + (light ** 1.7) * 125, 0, 255).astype(np.uint8)
rose_colors = np.stack([rose_r, rose_g, rose_b], axis=1)

#Assign a permanent character from word stream to each rose vertex
rose_chars = np.array(
    [TEXT_STREAM[i % len(TEXT_STREAM)] for i in range(len(rose_x0))],
    dtype="<U1"
)
rose_chars[rose_chars == " "] = "•"

#Precompute 3D Stem & Leaves Vertices
stem_t = np.linspace(0, 1, 140)
stem_angles = np.linspace(0, 2 * np.pi, 10, endpoint=False)
ST, SA = np.meshgrid(stem_t, stem_angles)
st_f, sa_f = ST.flatten(), SA.flatten()

#Stem rises from y=0 to y=1.35 with a gentle 3D curve
stem_x0 = np.sin(st_f * 3.0) * 0.08 + 0.045 * np.cos(sa_f)
stem_y0 = st_f * 1.35
stem_z0 = 0.045 * np.sin(sa_f)
stem_colors = np.tile(np.array([35, 185, 75], dtype=np.uint8), (len(stem_x0), 1))
stem_chars = np.array([TEXT_STREAM[i % len(TEXT_STREAM)] for i in range(len(stem_x0))], dtype="<U1")
stem_chars[stem_chars == " "] = "@"

def make_leaf_3d(attach_h, side=1):
    lu = np.linspace(0, 1, 35)
    lv = np.linspace(-1, 1, 18)
    LU, LV = np.meshgrid(lu, lv)
    lu_f, lv_f = LU.flatten(), LV.flatten()
    width = np.sin(lu_f * np.pi) * 0.22
    lx = side * lu_f * 0.65
    ly = attach_h + np.sin(lu_f * np.pi) * 0.14 - lu_f * 0.05
    lz = lv_f * width + np.sin(lu_f * np.pi) * 0.06
    # Brighter central vein
    is_vein = np.abs(lv_f) < 0.15
    cols = np.where(is_vein[:, None], [120, 240, 110], [25, 160, 60]).astype(np.uint8)
    chars = np.array([TEXT_STREAM[i % len(TEXT_STREAM)] for i in range(len(lx))], dtype="<U1")
    chars[chars == " "] = "@"
    return lx, ly, lz, cols, chars, lu_f

l1_x, l1_y, l1_z, l1_col, l1_ch, l1_u = make_leaf_3d(0.55, side=-1)
l2_x, l2_y, l2_z, l2_col, l2_ch, l2_u = make_leaf_3d(0.82, side=1)

#3D Animation Loop
sys.stdout.write("\033[?25l\033[2J")
frame_num = 0

try:
    while True:
        #Growth progresses smoothly from 0.0 to 1.0 over the first 90 frames
        growth = min(1.0, frame_num / 90.0)
        #Smooth ease-out curve for organic growth
        ease = 1 - (1 - growth) ** 3
        spin = frame_num * 0.055
        sway = np.sin(frame_num * 0.04) * 0.08

        xs, ys, zs, cols, chs = [], [], [], [], []

        #Growing Stem (grows upward with `ease`)
        stem_mask = st_f <= ease
        if np.any(stem_mask):
            xs.append(stem_x0[stem_mask])
            ys.append(stem_y0[stem_mask])
            zs.append(stem_z0[stem_mask])
            cols.append(stem_colors[stem_mask])
            chs.append(stem_chars[stem_mask])

        #Sprouting Leaves (appear once stem reaches their height)
        if ease > 0.35:
            leaf1_grow = min(1.0, (ease - 0.35) / 0.45)
            m1 = l1_u <= leaf1_grow
            xs.append(l1_x[m1] * leaf1_grow)
            ys.append(0.55 + (l1_y[m1] - 0.55) * leaf1_grow)
            zs.append(l1_z[m1] * leaf1_grow)
            cols.append(l1_col[m1])
            chs.append(l1_ch[m1])

        if ease > 0.52:
            leaf2_grow = min(1.0, (ease - 0.52) / 0.45)
            m2 = l2_u <= leaf2_grow
            xs.append(l2_x[m2] * leaf2_grow)
            ys.append(0.82 + (l2_y[m2] - 0.82) * leaf2_grow)
            zs.append(l2_z[m2] * leaf2_grow)
            cols.append(l2_col[m2])
            chs.append(l2_ch[m2])

        #Blooming 3D Rose Head at the tip of the growing stem
        if ease > 0.25:
            bloom = min(1.0, (ease - 0.25) / 0.75)
            stem_top_y = min(ease, 1.0) * 1.35
            stem_top_x = np.sin(min(ease, 1.0) * 3.0) * 0.08

            # Petals unfurl outward as `bloom` goes from 0 -> 1
            spread = 0.25 + 0.75 * bloom
            rx = rose_x0 * spread * bloom + stem_top_x
            ry = rose_y0 * bloom + stem_top_y + 0.18 * bloom
            rz = rose_z0 * spread * bloom

            xs.append(rx)
            ys.append(ry)
            zs.append(rz)
            cols.append(rose_colors)
            chs.append(rose_chars)

        #Combine all active 3D points
        X = np.concatenate(xs)
        Y = np.concatenate(ys) - 0.95  # Center vertically around 0
        Z = np.concatenate(zs)
        X = np.concatenate(xs)

        cols = np.concatenate(cols)    # <-- Add this line
        chs = np.concatenate(chs)

        #Apply 3D Y-axis rotation (spin) + gentle X-axis tilt toward viewer
        cos_s, sin_s = np.cos(spin), np.sin(spin)
        Xr = X * cos_s + Z * sin_s + sway * (Y + 0.95)
        Zr = -X * sin_s + Z * cos_s

        tilt = 0.42
        cos_t, sin_t = np.cos(tilt), np.sin(tilt)
        Yr = Y * cos_t - Zr * sin_t
        Zf = Y * sin_t + Zr * cos_t + 3.2  #Push forward from camera

        #Perspective projection to 2D terminal grid (aspect ratio 2.0)
        scale = 46.0
        px = np.round(cx + (Xr / Zf) * scale * 2.0).astype(int)
        py = np.round(H * 0.56 - (Yr / Zf) * scale).astype(int)

        #Vectorized Z-buffer: sort far-to-near so front petals overwrite back ones
        valid = (px >= 0) & (px < W) & (py >= 0) & (py < H)
        px, py, z_val, c_val, ch_val = px[valid], py[valid], Zf[valid], cols[valid], chs[valid]

        order = np.argsort(-z_val)  #Far to near
        px, py, c_val, ch_val = px[order], py[order], c_val[order], ch_val[order]

        canvas = np.full((H, W), " ", dtype="<U1")
        r_buf = np.zeros((H, W), dtype=np.uint8)
        g_buf = np.zeros((H, W), dtype=np.uint8)
        b_buf = np.zeros((H, W), dtype=np.uint8)

        #Painter's algorithm in NumPy (fast C-level array indexing)
        canvas[py, px] = ch_val
        r_buf[py, px] = c_val[:, 0]
        g_buf[py, px] = c_val[:, 1]
        b_buf[py, px] = c_val[:, 2]

        #Build colored ANSI frame string
        lines = []
        for row_y in range(H):
            row_c = canvas[row_y]
            if np.all(row_c == " "):
                lines.append(" " * W)
                continue
            row_str = []
            for col_x in range(W):
                ch = row_c[col_x]
                if ch == " ":
                    row_str.append(" ")
                else:
                    row_str.append(
                        f"\033[38;2;{r_buf[row_y, col_x]};{g_buf[row_y, col_x]};{b_buf[row_y, col_x]}m{ch}"
                    )
            lines.append("".join(row_str) + "\033[0m")

        sys.stdout.write("\033[H" + "\n".join(lines))
        sys.stdout.flush()

        frame_num += 1
        time.sleep(0.025)

except KeyboardInterrupt:
    pass
finally:
    sys.stdout.write("\033[?25h\n")
