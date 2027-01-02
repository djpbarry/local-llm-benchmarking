# Import required libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops
from skimage.segmentation import find_contours

# --- Segmentation ---
# Extract the nuclear channel (channel index 0)
nuclei = img[:, :, 0]

# Compute Otsu's threshold (simple global grey-level thresholding)
threshold = threshold_otsu(nuclei)

# Binarise the image: pixels above threshold are foreground (cells)
mask = nuclei > threshold

# Label each connected component as a separate cell
labeled_image = label(mask)
n_cells = labeled_image.max()

# --- Overlay ---
# Display the nuclear channel with segmentation contours overlaid
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(nuclei, cmap='gray')

# Draw contours around each segmented cell
contours = find_contours(mask, 0.5)
for contour in contours:
    ax.plot(contour[:, 1], contour[:, 0], 'r', linewidth=1.5)

ax.set_title(f"Segmented nuclei: {n_cells} cells")
ax.axis('off')
plt.tight_layout()
plt.show()

# --- Markdown table ---
notes = "Otsu threshold applied to Hoechst channel; 4-connected labelling"
table = (
    f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |\n"
    f"|---|---|---|---|---|\n"
    f"| {filename} | Otsu | {threshold:.1f} | {n_cells} | {notes} |\n"
)
print(table)
