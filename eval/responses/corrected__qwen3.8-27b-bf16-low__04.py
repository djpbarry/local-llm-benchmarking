import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label

# ---------------------------------------------------------------------------
# 1. Extract the nuclear (Hoechst) channel – channel 0
# ---------------------------------------------------------------------------
nuclei = img[..., 0]

# ---------------------------------------------------------------------------
# 2. Compute a global threshold using Otsu's method
#    (separates the bimodal histogram of foreground/background intensities)
# ---------------------------------------------------------------------------
thresh = threshold_otsu(nuclei)

# ---------------------------------------------------------------------------
# 3. Binarise: pixels above the threshold are considered nuclear
# ---------------------------------------------------------------------------
binary = nuclei > thresh

# ---------------------------------------------------------------------------
# 4. Label connected components – each label corresponds to one detected cell
#    (note: touching nuclei will be merged into a single label)
# ---------------------------------------------------------------------------
labeled = label(binary)
n_cells = labeled.max()  # number of unique labels (0 = background)

# ---------------------------------------------------------------------------
# 5. Build a colour overlay: paint detected nuclei in solid red on a copy
# ---------------------------------------------------------------------------
overlay = img.copy()
mask = labeled > 0          # True wherever a nucleus was detected
overlay[mask, 0] = 255      # R channel → 255 (red)
overlay[mask, 1] = 0        # G channel → 0
overlay[mask, 2] = 0        # B channel → 0

# ---------------------------------------------------------------------------
# 6. Display original alongside the overlay
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].imshow(img, cmap='gray')
axes[0].set_title("Original (Hoechst channel)")
axes[0].axis('off')

axes[1].imshow(overlay)
axes[1].set_title(f"Segmented nuclei: {n_cells} cells detected")
axes[1].axis('off')

plt.tight_layout()
plt.show()

# ---------------------------------------------------------------------------
# 7. Print a summary table in Markdown
# ---------------------------------------------------------------------------
print(f"""
| Filename | Thresholding Method | Threshold Value | Number of Cells | Notes |
|----------|--------------------:|----------------:|----------------:|-------|
| {filename} | Otsu | {thresh:.1f} | {n_cells} | Touching nuclei are merged into a single label; count is a lower bound |
""")
