# img and filename are already defined in this notebook
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label, find_contours
from skimage.util import img_as_float
from IPython.display import Markdown, display

# 1) Use only the bright nuclear channel: Hoechst = channel 0
nuc = img[..., 0]

# 2) Simple global grey-level thresholding using Otsu's method
thr = threshold_otsu(nuc)
mask = nuc > thr

# 3) Count connected nuclear objects.
#    connectivity=2 gives 8-connected components, so diagonally touching pixels are joined.
labels = label(mask, connectivity=2)
n_cells = int(labels.max())  # background label is 0, so max label = number of objects

# 4) Make a displayable RGB image from the 4-channel image.
#    This is only for visualization: actin = red, nuclei = green, tubulin = blue.
#    YAP/TAZ is ignored in the displayed overlay.
rgb = img_as_float(np.stack([img[..., 2], img[..., 0], img[..., 1]], axis=-1))

# 5) Overlay the segmented cell boundaries on the image
fig, ax = plt.subplots(figsize=(8, 6))
ax.imshow(rgb)
for contour in find_contours(mask, 0.5):
    # contour points are (row, col), but matplotlib plot uses (x, y) = (col, row)
    ax.plot(contour[:, 1], contour[:, 0], color="yellow", linewidth=1)
ax.set_title(f"Segmented nuclei (Otsu threshold = {thr:.2f})")
ax.axis("off")
plt.show()

# 6) Print a markdown summary table
notes = (
    "Global Otsu thresholding on the Hoechst channel; 8-connected labeling. "
    "Touching nuclei may be merged and therefore counted as one cell."
)
display(Markdown(f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global grey-level threshold | {thr:.2f} | {n_cells} | {notes} |
"""))
