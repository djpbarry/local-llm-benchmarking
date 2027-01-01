import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from skimage.color import label2rgb

# --- Extract the nuclear (Hoechst) channel ---
nuclei = img[..., 0]

# --- Apply Otsu's method to find an optimal grey-level threshold ---
# Otsu maximises the between-class variance of pixel intensities
threshold = threshold_otsu(nuclei)
binary = nuclei > threshold  # True = nuclear pixel, False = background

# --- Label connected components to count individual nuclei ---
# Each distinct region gets a unique integer label; 0 = background
labeled = label(binary)
n_cells = labeled.max()  # number of connected components = cell count

# --- Build a colour overlay on the nuclear channel for visualisation ---
overlay = label2rgb(
    labeled,
    image=nuclei,   # grayscale background
    alpha=0.4,      # transparency of the coloured labels
    bg_label=0      # background stays as-is
)

# --- Display original nuclear channel alongside the segmentation overlay ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].imshow(nuclei, cmap="gray")
axes[0].set_title("Nuclear channel (Hoechst)")
axes[1].imshow(overlay)
axes[1].set_title(f"Segmented cells (n = {n_cells})")
for ax in axes:
    ax.axis("off")
plt.tight_layout()
plt.show()

# --- Print results as a markdown table ---
notes = (
    "Simple Otsu thresholding + connected-component labelling. "
    "Touching/overlapping nuclei will be merged into a single object, "
    "so the true cell count is likely higher than reported."
)
print(f"| Input filename | Thresholding method | Threshold value | Number of cells | Notes |")
print(f"|---|---|---|---|---|")
print(f"| {filename} | Otsu | {threshold:.1f} | {n_cells} | {notes} |")
