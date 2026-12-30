# Import required libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops
from skimage.segmentation import mark_boundaries

# --- Extract the nuclear channel (channel 0: Hoechst) ---
nuclear = img[:, :, 0]

# --- Apply Otsu's method for automatic grey-level thresholding ---
thresh = threshold_otsu(nuclear)
binary = nuclear > thresh  # True where pixels are above threshold (nuclei)

# --- Label connected components to count individual cells ---
labels = label(binary)
num_cells = labels.max()  # Number of unique labels (background = 0)

# --- Create overlay: original nuclear channel with segmentation boundaries ---
overlay = mark_boundaries(nuclear / nuclear.max(), labels, color=(1, 0, 0))

# --- Display the overlay ---
plt.figure(figsize=(8, 8))
plt.imshow(overlay, cmap='gray')
plt.title(f"Segmented nuclei (n = {num_cells})")
plt.axis('off')
plt.tight_layout()
plt.show()

# --- Print results as a markdown table ---
print(f"""
| Input filename | Thresholding method | Threshold value | Number of cells | Notes |
|---|---|---|---|---|
| `{filename}` | Otsu's method | {thresh:.2f} | {num_cells} | No size filtering applied; all connected components counted |
""")
