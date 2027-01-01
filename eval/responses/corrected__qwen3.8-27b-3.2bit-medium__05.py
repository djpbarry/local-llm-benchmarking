import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from scipy.ndimage import label
from IPython.display import display, Markdown

# ------------------------------------------------------------------
# 1. Extract the nuclear (Hoechst) channel from the multichannel image
# ------------------------------------------------------------------
nuclei = img[..., 0]          # shape (501, 667), the 4th channel

# ------------------------------------------------------------------
# 2. Global grey-level thresholding (Otsu's method)
#    – picks the threshold that maximises between-class variance
# ------------------------------------------------------------------
thresh = threshold_otsu(nuclei)
mask = nuclei > thresh        # binary mask: True where a nucleus is present

# ------------------------------------------------------------------
# 3. Count connected components (each blob ≈ one cell nucleus)
#    – 4-connectivity to avoid diagonal merging
# ------------------------------------------------------------------
labels, n_cells = label(mask, structure=np.array([[0,1,0],[1,1,1],[0,1,0]]))

# ------------------------------------------------------------------
# 4. Overlay: coloured segmentation on top of the nuclear channel
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(nuclei, cmap='gray')                       # background: nuclear channel
ax.imshow(labels, alpha=0.4, cmap='nipy_spectral')   # colour each label
ax.set_title(f"Segmented nuclei – {n_cells} cells detected")
ax.axis('off')
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 5. Markdown summary table
# ------------------------------------------------------------------
table = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| `{filename}` | Otsu (global) | {thresh:.2f} | {n_cells} | 4-connected labelling on Hoechst channel; touching nuclei may be under-counted as a single blob |
"""
display(Markdown(table))
