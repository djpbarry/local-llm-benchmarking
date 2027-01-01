# Import necessary libraries
import numpy as np
from skimage.filters import threshold_otsu
from skimage.measure import label, find_contours
import matplotlib.pyplot as plt

# --- Configuration ---
filename = "your_image.tif"  # <-- Update this to your actual filename
nuc_channel = 0              # Index of the Hoechst/nuclear channel (first channel)

# --- Extract the nuclear channel ---
# Assumes img shape is (Y, X, C); adjust index if your loader gives (C, Y, X)
nuc = img[:, :, nuc_channel] if img.ndim == 3 else img[nuc_channel, :, :]

# --- Simple grey-level thresholding (Otsu's method) ---
thresh_val = threshold_otsu(nuc)       # Compute Otsu threshold
binary = nuc > thresh_val              # Binarise: True where nuclei are present

# --- Label connected components to count cells ---
labeled = label(binary)
num_cells = labeled.max()              # Number of distinct connected regions

# --- Overlay: original image with cell boundaries ---
fig, ax = plt.subplots(figsize=(8, 8))
# Display the full multichannel image (pseudo-coloured or first channel)
if img.ndim == 3:
    ax.imshow(img, cmap="gray")        # Show grayscale composite (or adjust as needed)
else:
    ax.imshow(img[nuc_channel], cmap="gray")
# Draw contours of each segmented cell
contours = find_contours(labeled, 0.5)
for cnt in contours:
    ax.plot(cnt[:, 1], cnt[:, 0], color="red", linewidth=1)
ax.set_title(f"Segmented Cells: {num_cells}")
ax.axis("off")
plt.tight_layout()
plt.show()

# --- Markdown table output ---
notes = "Otsu threshold applied to Hoechst channel; connected components used for cell count."
print(f"""
| Input filename | Thresholding method | Threshold value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {thresh_val:.1f} | {num_cells} | {notes} |
""")
