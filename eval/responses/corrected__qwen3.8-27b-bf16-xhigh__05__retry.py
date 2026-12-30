# Import required packages
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from IPython.display import display, Markdown

# Extract the nuclear channel (Hoechst)
nuc = img[..., 0].astype(float)

# Use Otsu's method to choose a global grey-level threshold
threshold = threshold_otsu(nuc)

# Create a binary mask of the nuclei
mask = nuc > threshold

# Label connected components in the binary mask.
# For a 2D image, connectivity=2 means 8-connected neighbours.
labels, n_cells = label(mask, connectivity=2)

# Make an RGB copy of the image for the overlay (ignore the 4th channel)
rgb = img[..., :3].astype(float)

# Normalise the RGB image to [0, 1]
if rgb.max() > 0:
    rgb = rgb / rgb.max()

# Create an overlay by highlighting the detected nuclei in green
overlay = rgb.copy()
overlay[mask] = 0.5 * overlay[mask] + 0.5 * np.array([0.0, 1.0, 0.0])

# Show the overlay
plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.axis("off")
plt.title(f"Segmented cells: {n_cells}")
plt.show()

# Build a Markdown table summarising the results
md = f"""| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global thresholding | {threshold:.3f} | {n_cells} | Connected-component count on the Hoechst channel; touching nuclei may merge into one object. |"""

# Display the Markdown table
display(Markdown(md))
