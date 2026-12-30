import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import label
from skimage.filters import threshold_otsu
from IPython.display import display, Markdown

# --- 1. Extract the nuclear (Hoechst) channel ---
nuclear = img[..., 0]

# --- 2. Apply Otsu's method to find an optimal grey-level threshold ---
threshold = threshold_otsu(nuclear)
binary = nuclear > threshold  # True where nuclei are

# --- 3. Label connected components to count individual cells ---
labeled, num_cells = label(binary)

# --- 4. Build an overlay: blend a green tint onto the segmented nuclei ---
overlay = img[..., :3].astype(float)          # use RGB channels only
green = np.array([0, 220, 0])
overlay[binary] = 0.5 * overlay[binary] + 0.5 * green  # 50/50 blend

# --- 5. Display the overlay ---
plt.figure(figsize=(10, 7))
plt.imshow(overlay.astype(np.uint8))
plt.title(f"Segmented nuclei — {num_cells} cells detected")
plt.axis("off")
plt.tight_layout()
plt.show()

# --- 6. Print a summary table in markdown ---
table = (
    f"| Input filename | Thresholding method | Threshold value | Number of cells | Notes |\n"
    f"|----------------|--------------------|-----------------|-----------------|-------|\n"
    f"| {filename} | Otsu's method | {threshold:.2f} | {num_cells} | "
    f"Touching/overlapping nuclei will be merged and undercounted |\n"
)
display(Markdown(table))
