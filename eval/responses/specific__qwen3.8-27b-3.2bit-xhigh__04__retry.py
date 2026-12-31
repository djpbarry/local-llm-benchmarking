# ---------------------------------------------------------------------
# Corrected script: no cv2 required.
# Uses NumPy for Otsu thresholding and connected-component counting.
# If scipy is available it is used for counting; otherwise a simple
# pure-Python flood-fill fallback is used.
# ---------------------------------------------------------------------
import numpy as np
import matplotlib.pyplot as plt

# Use `filename` if it already exists; otherwise try image metadata.
if "filename" not in globals():
    filename = getattr(img, "filename", None) or getattr(img, "file_name", "unknown")

# Convert to NumPy and remove singleton dimensions, e.g. Z = 1.
img_arr = np.asarray(img)
img_arr = np.squeeze(img_arr)

# If a Z axis is still present, analyse the first 2D Z plane.
if img_arr.ndim == 4:
    img_arr = img_arr[0]

# Detect whether the image is channel-last or channel-first.
if img_arr.ndim == 3:
    if 2 <= img_arr.shape[-1] <= 4:
        # Shape like (H, W, channels).
        has_channels = True
        channel_axis = -1
    elif 2 <= img_arr.shape[0] <= 4:
        # Shape like (channels, H, W).
        has_channels = True
        channel_axis = 0
    else:
        has_channels = False
        channel_axis = None
else:
    has_channels = False
    channel_axis = None

# Move channel-first images to channel-last: (4, H, W) -> (H, W, 4).
if has_channels and channel_axis == 0:
    img_arr = np.moveaxis(img_arr, 0, -1)

# Channel 0 is the nuclear channel: Hoechst.
if has_channels:
    nuclear = img_arr[..., 0]
else:
    nuclear = img_arr

# If a Z plane remains, take the first plane.
if nuclear.ndim == 3:
    nuclear = nuclear[0]

# Convert a non-negative image/channel to 0-255 uint8 for thresholding/display.
def to8(x):
    x = np.asarray(x, dtype=np.float32)
    mx = x.max()
    if mx == 0:
        return np.zeros(x.shape, dtype=np.uint8)
    return np.clip(x / mx * 255.0, 0, 255).astype(np.uint8)

# Otsu grey-level thresholding on a 8-bit image.
# Returns the threshold value; foreground is pixels strictly above it.
def otsu_threshold(img8):
    hist, _ = np.histogram(img8, bins=256, range=(0, 256))
    total = hist.sum()
    if total == 0:
        return 0

    p = hist / total
    values = np.arange(256)
    global_mean = np.sum(values * p)

    # w1 = probability mass up to this intensity level.
    w1 = np.cumsum(p)

    # s1 = weighted cumulative probability mass up to this intensity level.
    s1 = np.cumsum(values * p)

    # Mean of background class for each possible threshold.
    mean1 = np.zeros(256, dtype=float)
    valid_bg = w1 > 0
    mean1[valid_bg] = s1[valid_bg] / w1[valid_bg]

    # Mean of foreground class for each possible threshold.
    mean2 = np.zeros(256, dtype=float)
    valid_fg = w1 < 1
    mean2[valid_fg] = (global_mean - mean1[valid_fg]) / (1 - w1[valid_fg])

    # Between-class variance for each possible threshold.
    between = np.zeros(256, dtype=float)
    valid = valid_bg & valid_fg
    between[valid] = w1[valid] * (1 - w1[valid]) * (mean1[valid] - mean2[valid]) ** 2

    # Otsu threshold is the intensity giving maximum between-class variance.
    return int(np.argmax(between))

# Apply thresholding to the nuclear channel.
nuc8 = to8(nuclear)
thr = otsu_threshold(nuc8)
mask = nuc8 > thr

# Count connected components in the binary mask.
# Prefer scipy if available; otherwise use a simple pure-Python fallback.
try:
    from scipy.ndimage import label

    # structure = ones((3, 3)) gives 8-connected components.
    labels, n_components = label(mask, structure=np.ones((3, 3), dtype=int))
    num_cells = int(n_components)

except ImportError:
    # Fallback: pure-Python 8-connected flood fill.
    H, W = mask.shape
    visited = np.zeros_like(mask, dtype=bool)
    num_cells = 0

    # Store all foreground pixels once to avoid repeated scanning.
    ys, xs = np.nonzero(mask)

    for y, x in zip(ys, xs):
        if not visited[y, x]:
            # Found a new connected component.
            num_cells += 1

            # Iterative flood fill using a stack.
            stack = [(y, x)]
            visited[y, x] = True

            while stack:
                cy, cx = stack.pop()

                # 8-neighbour offsets.
                for dy, dx in ((-1, -1), (-1, 0), (-1, 1),
                               (0, -1), (0, 1),
                               (1, -1), (1, 0), (1, 1)):
                    ny, nx = cy + dy, cx + dx

                    # Ignore out-of-bounds neighbours.
                    if 0 <= ny < H and 0 <= nx < W:
                        if mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            stack.append((ny, nx))

# Build an RGB composite for the overlay:
# red = nuclei/Hoechst, green = tubulin, blue = actin/phalloidin.
# YAP/TAZ is omitted because RGB can display only three channels.
if has_channels:
    channels = [to8(img_arr[..., i]) for i in range(min(3, img_arr.shape[-1]))]

    # If fewer than 3 channels are present, pad with the last available one.
    channels += [channels[-1]] * (3 - len(channels))
    rgb = np.stack(channels, axis=-1)
else:
    # If no channel axis is detected, display the nuclear image as greyscale RGB.
    rgb = np.stack([nuc8] * 3, axis=-1)

# Overlay: paint segmented nuclei in magenta on the composite image.
overlay = rgb.copy()
overlay[mask] = [255, 0, 255]

# Display the overlay.
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(overlay)
ax.set_title(f"Segmented cells: {num_cells}")
ax.axis("off")
plt.show()

# Markdown table with the requested columns.
notes = (
    "Otsu thresholding on the 8-bit normalized Hoechst channel; "
    "8-connected components counted; no size filtering; "
    "RGB overlay: Hoechst/Tubulin/Actin; YAP/TAZ not shown."
)

table = (
    "\n"
    "| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |\n"
    "|---|---|---|---|---|\n"
    f"| {filename} | Otsu (grayscale) | {thr:.2f} | {num_cells} | {notes} |\n"
)

# Render markdown in Jupyter if possible; otherwise print raw markdown.
try:
    from IPython.display import Markdown, display
    display(Markdown(table))
except Exception:
    print(table)
