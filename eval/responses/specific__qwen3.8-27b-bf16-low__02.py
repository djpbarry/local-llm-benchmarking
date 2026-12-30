import numpy as np
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops
import matplotlib.pyplot as plt

# ── Step 1: Extract the nuclear (Hoechst) channel ──────────────────────────
# Channel 0 = Nuclei, assuming shape is (height, width, n_channels)
nuclear = img[:, :, 0]

# ── Step 2: Threshold using Otsu's method (simple grey-level thresholding) ──
# Otsu automatically finds the optimal threshold that minimises intra-class variance
threshold = threshold_otsu(nuclear)
binary = nuclear > threshold

# ── Step 3: Label connected components and count cells ──────────────────────
# Each contiguous region of True pixels becomes a unique label
labeled = label(binary)

# Filter out small regions (noise) that are too small to be real nuclei
regions = regionprops(labeled)
min_size = 50  # minimum pixel area for a valid nucleus
valid_regions = [r for r in regions if r.area >= min_size]
n_cells = len(valid_regions)

# ── Step 4: Display overlay of segmented cells on the nuclear channel ───────
# Build a 3-channel RGB overlay: red = original, blue = segmentation mask
overlay = np.zeros((*nuclear.shape, 3), dtype=np.uint8)
overlay[:, :, 0] = nuclear                          # R: original intensity
overlay[:, :, 2] = (binary * 255).astype(np.uint8)  # B: segmented nuclei

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].imshow(nuclear, cmap='gray')
axes[0].set_title('Nuclear Channel (Hoechst)')
axes[0].axis('off')

axes[1].imshow(overlay)
axes[1].set_title(f'Segmented Cells (n = {n_cells})')
axes[1].axis('off')

plt.tight_layout()
plt.show()

# ── Step 5: Print results as a markdown table ───────────────────────────────
print(f"| Input Filename | Thresholding Method | Threshold Value | Number of Cells | Notes |")
print(f"|---|---|---|---|---|")
print(f"| `{filename}` | Otsu's method | {threshold:.2f} | {n_cells} | "
      f"Minimum region size filter: {min_size} px² |")
