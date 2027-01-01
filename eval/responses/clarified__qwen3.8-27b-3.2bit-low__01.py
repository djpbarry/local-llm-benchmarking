# Import required libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage.measure import label, find_contours, regionprops
from skimage.filters import threshold_otsu

# --------------------------------------------------------------------
# 1. Extract the nuclear (Hoechst) channel — first channel in the stack
#    Assuming img has shape (C, H, W) as is standard for multi-channel TIFs
# --------------------------------------------------------------------
nuclear = img[0]

# --------------------------------------------------------------------
# 2. Apply Otsu's method to obtain an automatic grey-level threshold
# --------------------------------------------------------------------
threshold = threshold_otsu(nuclear)
binary = nuclear > threshold

# --------------------------------------------------------------------
# 3. Label connected components and filter out tiny noise blobs
#    (objects smaller than 50 pixels are discarded)
# --------------------------------------------------------------------
labels = label(binary)
props = regionprops(labels)
n_cells = sum(1 for p in props if p.area >= 50)

# Re-label keeping only valid regions so contours are clean
valid_labels = np.zeros_like(labels)
for p in props:
    if p.area >= 50:
        valid_labels[p.label] = p.label

# --------------------------------------------------------------------
# 4. Display the nuclear channel with cell contours overlaid
# --------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclear, cmap='gray', label='Nuclei (Hoechst)')
contours = find_contours(valid_labels, 0.5)
for c in contours:
    ax.plot(c[:, 1], c[:, 0], 'r-', linewidth=1)
ax.set_title(f'Cell count: {n_cells}')
ax.axis('off')
plt.tight_layout()
plt.show()

# --------------------------------------------------------------------
# 5. Print a markdown summary table
# --------------------------------------------------------------------
print(f"""
| Input filename | Thresholding method | Threshold value | Number of cells | Notes |
|:---|:---|:---|:---|:---|
| {filename} | Otsu | {threshold:.2f} | {n_cells} | Objects < 50 px² excluded as noise |
""")
