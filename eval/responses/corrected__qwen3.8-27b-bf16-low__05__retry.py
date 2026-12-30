# Import required libraries
from skimage.filters import threshold_otsu
from skimage.feature import peak_local_max
from skimage.segmentation import watershed
from scipy import ndimage as ndi
import numpy as np
import matplotlib.pyplot as plt

# --- 1. Extract the nuclear channel (Hoechst, index 0) ---
nuclei = img[..., 0]

# --- 2. Segment nuclei using Otsu's grey-level threshold ---
# Otsu automatically picks the optimal threshold by minimising intra-class variance
thresh = threshold_otsu(nuclei)
mask = nuclei > thresh  # Binary mask: True where nuclei are

# --- 3. Separate touching nuclei via distance transform + watershed ---
# Euclidean distance from each foreground pixel to the nearest background pixel
distance = ndi.distance_transform_edt(mask)

# Find local maxima in the distance transform – these are the "centres" of nuclei
# min_distance prevents multiple peaks within a single nucleus
coords = peak_local_max(distance, min_distance=10, labels=mask)

# Build marker image: assign each peak a unique integer label (vectorised)
markers = np.zeros(nuclei.shape, dtype=int)
markers[coords[:, 0], coords[:, 1]] = np.arange(1, len(coords) + 1)

# Watershed from markers over the negative distance image, constrained to the mask
labels = watershed(-distance, markers, mask=mask)

# --- 4. Count the cells ---
n_cells = labels.max()  # The highest label ID equals the number of objects

# --- 5. Create an overlay: original image with segmented nuclei highlighted ---
overlay = img.copy().astype(float)
# Tint the nuclear mask red (blend 50/50 with the original)
overlay[mask] = 0.5 * overlay[mask] + 0.5 * np.array([255, 0, 0])

# Plot the overlay
plt.figure(figsize=(10, 7))
plt.imshow(overlay.astype(np.uint8))
plt.title(f"Cell segmentation overlay  ({n_cells} cells detected)")
plt.axis("off")
plt.tight_layout()
plt.show()

# --- 6. Print results as a markdown table ---
print(f"| Input filename | Thresholding method | Threshold value | Number of cells | Notes |")
print(f"|---|---|---|---|---|")
print(f"| {filename} | Otsu | {thresh:.1f} | {n_cells} | "
      f"Distance transform + watershed used to split touching nuclei; "
      f"min_distance=10 px for peak detection |")
