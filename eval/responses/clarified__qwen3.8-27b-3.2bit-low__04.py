import numpy as np
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops
from skimage.segmentation import find_boundaries
import matplotlib.pyplot as plt

# Extract nuclear channel (assumes img shape is (channels, rows, cols))
nuclei = img[0]

# Otsu's thresholding on the nuclear channel
threshold = threshold_otsu(nuclei)
binary = nuclei > threshold

# Label connected components (each blob = potential cell)
labeled = label(binary)

# Filter out small regions (noise/artefacts) using a minimum area
min_area = 50
props = regionprops(labeled)
cell_labels = [p.label for p in props if p.area >= min_area]
num_cells = len(cell_labels)

# Reconstruct a clean mask containing only valid cells
cell_mask = np.isin(labeled, cell_labels)

# Overlay: nuclear channel (grayscale) with cell boundaries in red
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap='gray')
ax.imshow(find_boundaries(cell_mask, mode='thin'), cmap='Reds', alpha=0.6)
ax.set_title(f'Segmented cells: {num_cells}')
plt.tight_layout()
plt.show()

# Markdown summary table
print(f"""| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| `{filename}` | Otsu | {threshold:.1f} | {num_cells} | Min area filter: {min_area} px² |""")
