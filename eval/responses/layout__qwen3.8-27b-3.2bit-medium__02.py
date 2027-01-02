# === Cell counting from a 4-channel fluorescence image ===
# Image already loaded into `img` with shape (501, 667, 4)
# Channels: 0=Nuclei(Hoechst), 1=Tubulin, 2=Actin(Phalloidin), 3=YAP/TAZ

import numpy as np
from scipy.ndimage import label
from skimage.filters import threshold_otsu
import matplotlib.pyplot as plt

# Filename (set this to your actual file path)
filename = "cells.tif"  # <-- change to your file path

# --- 1. Extract the nuclear (Hoechst) channel ---
nuclei = img[:, :, 0]

# --- 2. Simple grey-level thresholding (Otsu's method) ---
threshold = threshold_otsu(nuclei)   # compute the optimal threshold
mask = nuclei > threshold             # binary mask: True where nucleus pixels

# --- 3. Count cells via connected-component labelling ---
labeled, num_cells = label(mask)     # each connected region = one cell

# --- 4. Overlay: grayscale nuclear channel + red mask ---
fig, ax = plt.subplots(figsize=(8, 6))
ax.imshow(nuclei, cmap='gray')          # original nuclear channel
ax.imshow(mask, cmap='Reds', alpha=0.4) # segmentation overlay
ax.set_title(f"Segmented cells ({num_cells} detected)")
ax.axis('off')
plt.show()

# --- 5. Markdown summary table ---
print(f"""
| Column | Value |
|--------|-------|
| Input filename | {filename} |
| Thresholding method | Otsu |
| Thresholding value | {threshold:.1f} |
| Number of cells | {num_cells} |
| Notes | Binary mask from single threshold on Hoechst channel; no size/shape filtering applied |
""")
