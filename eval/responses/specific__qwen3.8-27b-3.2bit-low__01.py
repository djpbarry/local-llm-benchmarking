import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from IPython.display import Markdown, display

# ------------------------------------------------------------------
# 1. EXTRACT THE NUCLEAR (HOECHST) CHANNEL
#    Channel 0 = Nuclei (Hoechst) in the multichannel stack
# ------------------------------------------------------------------
nuclear = img[0]

# ------------------------------------------------------------------
# 2. THRESHOLD THE NUCLEAR CHANNEL
#    Otsu's method automatically finds the optimal threshold value
#    that best separates foreground (nuclei) from background
# ------------------------------------------------------------------
threshold = threshold_otsu(nuclear)          # compute Otsu threshold
binary = nuclear > threshold                  # binary mask (True = nucleus)

# ------------------------------------------------------------------
# 3. COUNT CELLS VIA CONNECTED-COMPONENT LABELLING
#    Each connected region in the binary mask is one nucleus
# ------------------------------------------------------------------
labeled = label(binary)                       # assign a unique ID to each region
num_cells = labeled.max()                     # max label = number of cells (0 = background)

# ------------------------------------------------------------------
# 4. DISPLAY: OVERLAY OF SEGMENTATION ON THE NUCLEAR CHANNEL
#    Nuclear channel shown in greyscale; segmentation in semi-transparent red
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclear, cmap='gray')               # background: raw nuclear image
# Use a masked array so background (label 0) is not drawn
overlay = np.ma.masked_where(labeled == 0, labeled)
ax.imshow(overlay, cmap='autumn', alpha=0.4)  # overlay: coloured segmentation
ax.set_title(f'Segmented nuclei: {num_cells}')
ax.axis('off')
plt.show()

# ------------------------------------------------------------------
# 5. RESULTS TABLE (Markdown)
# ------------------------------------------------------------------
display(Markdown(f"""
| Column | Value |
|--------|-------|
| Input filename | `{filename}` |
| Thresholding method | Otsu's method |
| Thresholding value | {threshold:.2f} |
| Number of cells | {num_cells} |
| Notes | Simple Otsu threshold on Hoechst channel; no morphological post-processing (e.g. hole-filling, opening) applied. Small isolated regions may represent noise or fragmentary nuclei. |
"""))
