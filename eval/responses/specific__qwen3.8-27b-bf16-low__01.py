import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label, find_contours
from IPython.display import display, Markdown

# ------------------------------------------------------------------
# 1. EXTRACT NUCLEAR CHANNEL (index 0 = Hoechst)
# ------------------------------------------------------------------
nuclei = img[:, :, 0]

# ------------------------------------------------------------------
# 2. GREY-LEVEL THRESHOLDING (Otsu's method)
#    Otsu automatically picks the threshold that minimises
#    intra-class variance between foreground and background.
# ------------------------------------------------------------------
thresh = threshold_otsu(nuclei)   # scalar threshold value
binary = nuclei > thresh          # True = nucleus pixel, False = background

# ------------------------------------------------------------------
# 3. SEGMENT & COUNT CELLS
#    Each connected component of the binary mask = one nucleus = one cell
# ------------------------------------------------------------------
labels  = label(binary)           # integer label map (0 = background)
n_cells = labels.max()            # number of distinct cells

# ------------------------------------------------------------------
# 4. OVERLAY: cell boundaries drawn on the original multichannel image
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(img)

# find_contours returns coordinate lists for every boundary in the mask
for c in find_contours(binary, 0.5):
    ax.plot(c[:, 1], c[:, 0], 'r-', linewidth=1.5)

ax.set_title(f"Segmented cells: {n_cells}", fontsize=14)
ax.axis('off')
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 5. RESULTS TABLE (markdown)
# ------------------------------------------------------------------
table = f"""
| Input Filename | Thresholding Method | Threshold Value | Number of Cells | Notes |
|:---:|:---:|:---:|:---:|:---|
| `{filename}` | Otsu | {thresh:.2f} | {n_cells} | Channel 0 (Hoechst) used for segmentation; no morphological post-processing applied |
"""
display(Markdown(table))
