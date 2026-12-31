import numpy as np
from scipy import ndimage
import matplotlib.pyplot as plt
from IPython.display import Markdown, display

# ------------------------------------------------------------------
# 1. Use the nuclear channel only
# ------------------------------------------------------------------
# Channel 0 is Hoechst / nuclei
nuc = img[..., 0]

# ------------------------------------------------------------------
# 2. Simple global grey-level thresholding
# ------------------------------------------------------------------
# Otsu's method automatically chooses a grey-level threshold that
# separates bright nuclei from the dark background.
thresh = ndimage.threshold_otsu(nuc)

# Pixels above the threshold are considered nuclear material
nuc_mask = nuc > thresh

# ------------------------------------------------------------------
# 3. Count cells as connected components
# ------------------------------------------------------------------
# Each connected region in the binary mask is counted as one cell.
# Note: strongly touching nuclei may remain merged.
_, n_cells = ndimage.label(nuc_mask)

# ------------------------------------------------------------------
# 4. Build an RGB display image from the fluorescence channels
# ------------------------------------------------------------------
# RGB order used here:
#   red   = tubulin
#   green = actin
#   blue  = nuclei
# The YAP/TAZ channel is not shown because RGB has only three colours.
rgb = np.stack([img[..., 1], img[..., 2], nuc], axis=-1).astype(np.float32)

# Rescale the image to 8-bit for clearer display
rgb *= 255.0 / max(float(rgb.max()), 1.0)
rgb = np.clip(rgb, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------
# 5. Overlay the segmented nuclei on the original image
# ------------------------------------------------------------------
# Blend the original RGB image with a red overlay where the mask is True
red_overlay = np.array([255, 0, 0], dtype=np.uint8)
overlay = 0.5 * rgb + 0.5 * (nuc_mask[..., None] * red_overlay)
overlay = np.clip(overlay, 0, 255).astype(np.uint8)

# Show the overlay
plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.axis("off")
plt.title(f"Segmented cells: {n_cells}")
plt.show()

# ------------------------------------------------------------------
# 6. Output a Markdown table summarising the result
# ------------------------------------------------------------------
table = f"""
| Input filename | Thresholding method | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global threshold | {float(thresh):.2f} | {n_cells} | Simple connected-component count; touching nuclei may merge into one object. |
"""
display(Markdown(table))
