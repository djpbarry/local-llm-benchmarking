# Import required libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label, find_contours

# --- 1. Extract the nuclear channel (channel 0 = Hoechst) ---
nuclei = img[:, :, 0]

# --- 2. Compute Otsu's threshold and binarise the image ---
# Otsu's method automatically picks the optimal grey-level threshold
# by minimising intra-class variance between foreground and background
thresh = threshold_otsu(nuclei)
binary = nuclei > thresh

# --- 3. Label connected components (each blob = one cell nucleus) ---
labeled = label(binary)
n_cells = labeled.max()  # number of unique labels = number of cells

# --- 4. Build an RGB overlay of the segmentation on the original image ---
# Start with a colour version of the original (repeated across 3 channels)
overlay = np.stack([img[:, :, 0], img[:, :, 1], img[:, :, 2]], axis=-1).astype(float)

# Draw contours of each nucleus in bright green on top of the original
for i in range(1, n_cells + 1):
    contours = find_contours(labeled == i, 0.5)
    for c in contours:
        for y, x in c:
            # Clamp coordinates to image bounds
            yi, xi = int(min(y, overlay.shape[0]-1)), int(min(x, overlay.shape[1]-1))
            overlay[yi, xi, 1] = 255  # green channel only

# --- 5. Display the overlay ---
plt.figure(figsize=(8, 8))
plt.imshow(overlay.astype(np.uint8))
plt.title(f"Segmented nuclei: {n_cells} cells (Otsu threshold = {thresh:.1f})")
plt.axis("off")
plt.tight_layout()
plt.show()

# --- 6. Print the results as a markdown table ---
print(f"""
| Input Filename | Thresholding Method | Threshold Value | Number of Cells | Notes |
|---|---|---|---|---|
| `{filename}` | Otsu's method | {thresh:.2f} | {n_cells} | Channel 0 (Hoechst) used for segmentation; 8-connectivity via `skimage.measure.label` |
""")
