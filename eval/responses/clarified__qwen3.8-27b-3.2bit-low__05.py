import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from scipy.ndimage import binary_fill_holes

# ------------------------------------------------------------------
# 1. Extract the nuclear channel (channel 0 = Hoechst)
#    Handles both (C, H, W) and (H, W, C) array layouts
# ------------------------------------------------------------------
nuclear = img[0] if img.shape[0] == 4 else img[:, :, 0]

# ------------------------------------------------------------------
# 2. Segment nuclei using Otsu's grey-level thresholding
# ------------------------------------------------------------------
thresh = threshold_otsu(nuclear)          # compute Otsu threshold
binary = nuclear > thresh                 # binary mask of nuclei

# Fill any holes inside the binary mask (e.g. dark spots within a nucleus)
binary = binary_fill_holes(binary)

# ------------------------------------------------------------------
# 3. Count cells = number of connected components in the binary mask
# ------------------------------------------------------------------
labeled = label(binary)
num_cells = labeled.max()                 # max label value = cell count (0 means none)

# ------------------------------------------------------------------
# 4. Overlay: nuclear channel (grey) with segmented mask (red, semi-transparent)
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclear, cmap='gray')           # background: raw nuclear image
ax.imshow(binary, cmap='Reds', alpha=0.4) # overlay: segmentation mask
ax.set_title(f'Segmented cells (n = {num_cells})')
ax.axis('off')
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 5. Markdown summary table
# ------------------------------------------------------------------
print(f"""| Filename | Method | Threshold | # Cells | Notes |
|---|---|---|---|---|
| `{filename}` | Otsu | {thresh:.1f} | {num_cells} | Holes filled; connected-component labelling |""")
