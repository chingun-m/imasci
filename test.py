import sys, time
import numpy as np

# 1. Define a tiny 7x9 target shape (1 = draw, 0 = empty)
mask = np.array(['',''
 ,''
 ,''
 ,''
 ,''
 ,''
 ,
])

words = "ILOVEYOU"
coords = np.argwhere(mask == 1)  # Get all (y, x) where mask is 1
canvas = np.full(mask.shape, " ", dtype="<U1")

sys.stdout.write("\033[?25l\033[2J")
for i, (y, x) in enumerate(coords):
    canvas[y, x] = words[i % len(words)]

    # Print the current state of the grid
    frame = "\n".join("".join(row) for row in canvas)
    sys.stdout.write("\033[H" + frame)
    sys.stdout.flush()
    time.sleep(0.05)

sys.stdout.write("\033[?25h\n")
