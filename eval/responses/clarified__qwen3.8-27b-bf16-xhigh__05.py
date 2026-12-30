# This cell assumes `img` and `filename` are already defined.
from skimage.filters import threshold_otsu
from scipy import ndimage
import matplotlib.pyplot as plt
import numpy as np
from IPython.display import Markdown, display

# Ensure img is a NumPy array so indexing and ndim work consistently.
img = np.asarray(img)

# 1) Get the nuclear channel (Hoechst, channel 0).
#    Supports common array layouts: (C, Y, X) or (Y, X, C).
if img.ndim == 3 and img.shape[0] == 4:      # channel-first, e.g. (4, Y, X)
    nuc = img[0]
elif img.ndim == 3 and img.shape[-1] == 4:   # channel-last, e.g. (Y, X, 4)
    nuc = img[..., 0]
else:                                        # already a 2D image
    nuc = img

# 2) Segment nuclei with simple global grey-level Otsu thresholding.
thr = threshold_otsu(nuc)
mask = nuc > thr

# 3) Fill holes inside nuclei and count connected foreground objects.
mask = ndimage.binary_fill_holes(mask)
_, n_cells = ndimage.label(mask)

# 4) Make a displayable RGB version of the original image.
#    Use actin/tubulin/Hoechst as red/green/blue where possible.
if img.ndim == 3 and img.shape[0] == 4:      # (4, Y, X)
    rgb = img[[2, 1, 0]].transpose(1, 2, 0)
elif img.ndim == 3 and img.shape[-1] == 4:   # (Y, X, 4)
    rgb = img[..., [2, 1, 0]]
else:                                        # single-channel fallback
    rgb = np.stack([nuc] * 3, axis=-1)

# 5) Convert to float and rescale to 0-1 for display.
rgb = rgb.astype(float)
rgb = (rgb - rgb.min()) / (rgb.max() - rgb.min() + 1e-12)

# 6) Show the original image with segmented nuclei overlaid in green.
plt.figure(figsize=(6, 6))
plt.imshow(rgb)
plt.imshow(np.ma.masked_where(~mask, mask), cmap='Greens', alpha=0.45)
plt.title(f'Segmented cells: {n_cells}')
plt.axis('off')
plt.show()

# 7) Output the requested markdown table.
display(Markdown(f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| `{filename}` | Otsu | {thr:.2f} | {n_cells} | Nuclear channel used; no size filtering; YAP/TAZ not used for segmentation; overlay shows actin/tubulin/Hoechst. |
"""))
