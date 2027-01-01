import numpy as np
from skimage.filters import threshold_otsu   # Otsu's automatic threshold
from skimage.measure import label             # connected-component labelling
import matplotlib.pyplot as plt
from IPython.display import Markdown, display

# ----------------------------------------------------------
# 1. Extract the nuclear channel (channel 0 = Hoechst)
# ----------------------------------------------------------
nuclei = img[0]

# ----------------------------------------------------------
# 2. Apply simple grey-level thresholding (Otsu's method)
#    Otsu automatically picks the threshold that minimises
#    intra-class variance, so no manual tuning is needed.
# ----------------------------------------------------------
thresh_value = threshold_otsu(nuclei)
binary_mask  = nuclei > thresh_value          # True where nuclei are present

# ----------------------------------------------------------
# 3. Count cells via connected-component labelling
#    Each distinct blob gets a unique integer label;
#    the maximum label value equals the number of cells.
# ----------------------------------------------------------
labeled_image = label(binary_mask)
num_cells     = labeled_image.max()

# ----------------------------------------------------------
# 4. Overlay: show the nuclei channel with the mask on top
# ----------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap='gray')                        # background: raw nuclei
ax.imshow(binary_mask, cmap='Reds', alpha=0.4)       # overlay: segmented cells
ax.set_title(f"Segmented cells (n = {num_cells})")
ax.axis('off')
plt.show()

# ----------------------------------------------------------
# 5. Results table (markdown)
# ----------------------------------------------------------
table = (
    f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |\n"
    f"|---|---|---|---|---|\n"
    f"| {filename} | Otsu | {thresh_value:.2f} | {num_cells} "
    f"| Simple grey-level thresholding applied to Hoechst channel; "
    f"cells counted via connected-component labelling |"
)
display(Markdown(table))
