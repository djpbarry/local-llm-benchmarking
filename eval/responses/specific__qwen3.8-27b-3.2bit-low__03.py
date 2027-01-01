# Import required libraries
import numpy as np
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops
import matplotlib.pyplot as plt
from IPython.display import Markdown, display

# --- Step 1: Extract the nuclear channel (Hoechst) ---
# img shape is assumed to be (channels, H, W); channel 0 = nuclei
nuclear = img[0]

# --- Step 2: Apply Otsu's threshold to segment nuclei ---
# Otsu's method automatically finds the optimal grey-level threshold
threshold = threshold_otsu(nuclear)

# Create a binary mask: pixels above threshold are foreground (nuclei)
binary = nuclear > threshold

# --- Step 3: Label connected components to count cells ---
# Each unique label corresponds to one detected cell/nucleus
labeled = label(binary)
num_cells = labeled.max()  # Maximum label value = number of cells

# --- Step 4: Create an overlay of segmented cells on the nuclear channel ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Left panel: original nuclear channel
axes[0].imshow(nuclear, cmap='gray')
axes[0].set_title("Nuclear Channel (Hoechst)")
axes[0].axis('off')

# Right panel: nuclear channel with segmentation overlay
axes[1].imshow(nuclear, cmap='gray')
axes[1].imshow(labeled, cmap='tab10', alpha=0.4)  # Colour overlay per cell
axes[1].set_title(f"Segmented Cells (n = {num_cells})")
axes[1].axis('off')

plt.tight_layout()
plt.show()

# --- Step 5: Build and display the markdown results table ---
# Collect metadata for the table
filename = filename  # User-defined variable holding the input filename
method = "Otsu's grey-level thresholding"
notes = f"Threshold value: {threshold:.1f}. Binary mask shape: {binary.shape}."

# Format the markdown table as a string
table = f"""
| Field | Value |
|-------|-------|
| Input filename | `{filename}` |
| Thresholding method | {method} |
| Thresholding value | {threshold:.1f} |
| Number of cells | {num_cells} |
| Notes | {notes} |
"""

# Display the table in the notebook
display(Markdown(table))
