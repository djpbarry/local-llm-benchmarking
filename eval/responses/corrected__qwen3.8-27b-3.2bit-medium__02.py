# --- Imports ---
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu   # automatic threshold from grey levels
from skimage.measure import label             # label connected components
import IPython                                # for rendering the markdown table

# --- Extract the nuclear (Hoechst) channel ---
# Channel 0 is the bright nuclear stain on a dark background
nuclei = img[..., 0]

# --- Threshold: Otsu's method on the grey levels of the nuclear channel ---
# Chooses the threshold that maximises the between-class variance
thresh = threshold_otsu(nuclei)
binary = nuclei > thresh                      # True = nucleus, False = background

# --- Count cells: each connected component in the binary mask is one nucleus ---
labeled = label(binary)                       # integer label map (0 = background)
num_cells = labeled.max()                     # number of distinct objects

# --- Overlay: original RGB image with the segmentation coloured on top ---
# Use a masked array so background (label 0) is transparent
seg_masked = np.ma.masked_where(labeled == 0, labeled)

fig, ax = plt.subplots(figsize=(10, 7))
ax.imshow(img)                                # original multichannel image
ax.imshow(seg_masked, cmap="nipy_spectral", alpha=0.4)  # colour overlay
ax.set_title(f"Nuclear segmentation — {num_cells} cells (Otsu t={thresh:.1f})")
ax.axis("off")
plt.tight_layout()
plt.show()

# --- Summary table (markdown) ---
table = (
    f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |\n"
    f"|---|---|---|---|---|\n"
    f"| `{filename}` | Otsu | {thresh:.1f} | {num_cells} "
    f"| Applied to Hoechst channel (ch. 0); some nuclei touching may cause undercount |\n"
)
IPython.display.Markdown(table)
