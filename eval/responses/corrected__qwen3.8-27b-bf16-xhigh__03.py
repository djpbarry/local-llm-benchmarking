# This cell assumes `img` and `filename` are already defined.
import numpy as np
import matplotlib.pyplot as plt
from skimage import exposure, measure
from IPython.display import display, Markdown

# Use the nuclear channel only: channel 0 = Hoechst nuclei
nuclei = img[..., 0]

# Simple global grey-level thresholding: Otsu threshold
threshold = exposure.threshold_otsu(nuclei)

# Binary mask: True where the nucleus signal is above threshold
nuclear_mask = nuclei > threshold

# Count cells as connected foreground regions.
# connectivity=1 means only orthogonal neighbours are joined.
labels = measure.label(nuclear_mask, background=0, connectivity=1)
n_cells = len(np.unique(labels)) - 1

# Make a displayable RGB image from the first three channels.
# The fourth channel is not shown because standard RGB display uses 3 channels.
img_display = img[..., :3].astype(float)

# Normalise for display, in case the data are 16-bit or otherwise not 0-1
max_intensity = img_display.max()
if max_intensity > 0:
    img_display = img_display / max_intensity

# Create overlay: keep the original image and tint segmented nuclei green
overlay = img_display.copy()
overlay[nuclear_mask] = 0.5 * overlay[nuclear_mask] + 0.5 * np.array([0.0, 1.0, 0.0])

# Show the overlay
plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.title(f"Segmented cells: {n_cells}")
plt.axis("off")
plt.show()

# Markdown summary table
threshold_value = int(round(threshold))
notes = (
    "Connected-component count after Otsu thresholding. "
    "Touching nuclei may be merged and therefore undercounted. "
    "Overlay uses the first three channels for RGB display."
)

markdown_table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global thresholding on nuclear channel | {threshold_value} | {n_cells} | {notes} |
"""

# Display the table as markdown
display(Markdown(markdown_table))
