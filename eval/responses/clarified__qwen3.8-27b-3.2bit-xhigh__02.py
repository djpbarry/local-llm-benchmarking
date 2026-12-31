# Count cells using the nuclear channel with simple Otsu grey-level thresholding.
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu   # Automatic grey-level threshold
from skimage.measure import label             # Connected-component labelling
from IPython.display import display_markdown  # Display the Markdown table nicely

# ---------------------------------------------------------------------
# 1. Extract the nuclear channel (Hoechst = channel 0).
#    Supports common shapes: (H, W), (4, H, W), and (H, W, 4).
# ---------------------------------------------------------------------
img = np.squeeze(np.asarray(img))  # Remove any singleton dimensions

# If a 4D stack remains, analyse the first slice only.
if img.ndim > 3:
    img = img[0]

# Choose the nuclear channel.
if img.ndim == 2:
    nuclear = img                       # Already single-channel
elif img.ndim == 3 and img.shape[-1] == 4:
    nuclear = img[..., 0]               # Channel-last: (H, W, 4)
elif img.ndim == 3 and img.shape[0] == 4:
    nuclear = img[0]                    # Channel-first: (4, H, W)
else:
    nuclear = img[..., 0]               # Fallback: use first channel

# ---------------------------------------------------------------------
# 2. Segment nuclei using a simple global grey-level threshold.
# ---------------------------------------------------------------------
threshold = threshold_otsu(nuclear)  # Compute Otsu threshold value
mask = nuclear > threshold           # Binary mask: True = nucleus

# ---------------------------------------------------------------------
# 3. Count cells: each connected component in the mask is one cell.
# ---------------------------------------------------------------------
labels, num_cells = label(mask, return_num=True)

# ---------------------------------------------------------------------
# 4. Overlay the segmented cells on the original nuclear image.
# ---------------------------------------------------------------------
plt.figure(figsize=(8, 8))
plt.imshow(nuclear, cmap='gray')             # Original nuclear channel
plt.imshow(mask, cmap='Reds', alpha=0.35)    # Overlay segmented cells
plt.title(f'Segmented cells: {num_cells}')
plt.axis('off')
plt.show()

# ---------------------------------------------------------------------
# 5. Display a Markdown table with the required columns.
# ---------------------------------------------------------------------
notes = "Nuclear channel = first channel; Otsu threshold; no size filtering."
md = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.2f} | {num_cells} | {notes} |
"""
display_markdown(md)
