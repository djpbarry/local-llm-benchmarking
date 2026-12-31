import numpy as np
import matplotlib.pyplot as plt
from skimage import measure
from skimage.filters import threshold_otsu

# Keep the existing filename variable if it is already defined
if 'filename' not in globals():
    filename = 'image.tif'

# Convert the loaded image to a NumPy array and remove trivial dimensions
img = np.squeeze(np.asarray(img))

# Extract the nuclear channel and the other channels for display.
# Supports (H, W, 4) and (4, H, W) channel layouts.
if img.ndim == 3 and img.shape[-1] == 4:
    nuclear = img[..., 0]        # Channel 1: Hoechst nuclei
    display = img[..., 1:4]      # Channels 2-4 for RGB display
else:
    nuclear = img[0]             # Channel-first layout: (4, H, W)
    display = np.moveaxis(img[1:4], 0, -1)

# Normalize the display channels to the range [0, 1]
display = np.stack([
    (display[..., i] - display[..., i].min()) /
    (display[..., i].max() - display[..., i].min() + 1e-12)
    for i in range(3)
], axis=-1)

# Simple grey-level thresholding on the nuclear channel using Otsu's method
if nuclear.max() > nuclear.min():
    threshold = threshold_otsu(nuclear)
else:
    threshold = nuclear.max() + 1.0  # No useful signal; avoid thresholding failure

# Create a binary mask of thresholded nuclear pixels
mask = nuclear > threshold

# Label connected components.
# In 2D, connectivity=2 means 8-connected neighbours.
labels = measure.label(mask, connectivity=2)
cell_count = int(labels.max())  # If no cells are found, this is 0

# Overlay the segmented cells on the RGB composite image
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(display)
ax.contour(mask, levels=[0.5], colors='magenta', linewidths=1)
ax.set_title(f'{cell_count} segmented cells')
ax.axis('off')
plt.show()

# Markdown table with summary information
notes = ('Otsu thresholding applied to the Hoechst channel; '
         'RGB composite uses channels 2-4; '
         'no area filtering or cleanup applied.')

print(f"""
| Input filename | Thresholding method | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.2f} | {cell_count} | {notes} |
""")
