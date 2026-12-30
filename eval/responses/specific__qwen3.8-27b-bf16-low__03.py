import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from IPython.display import display, Markdown

# ------------------------------------------------------------------
# 1. Extract the nuclei (Hoechst) channel — assumed to be channel 0
# ------------------------------------------------------------------
nuclei = img[:, :, 0]

# ------------------------------------------------------------------
# 2. Apply Otsu's method (automatic grey-level threshold)
#    This picks the optimal threshold that minimises intra-class
#    variance between foreground (nuclei) and background.
# ------------------------------------------------------------------
threshold = threshold_otsu(nuclei)
binary = nuclei > threshold  # True = nucleus pixel

# ------------------------------------------------------------------
# 3. Label connected components; each label = one cell nucleus
# ------------------------------------------------------------------
labeled = label(binary)
num_cells = labeled.max()  # number of unique non-zero labels

# ------------------------------------------------------------------
# 4. Build an RGB overlay:
#    - Background: nuclei channel shown in greyscale
#    - Segmented cells: filled in green for easy visual inspection
# ------------------------------------------------------------------
overlay = np.stack([nuclei, nuclei, nuclei], axis=-1).astype(np.float64)
overlay /= overlay.max()                          # normalise to [0, 1]
overlay[labeled > 0] = [0.0, 1.0, 0.0]           # paint nuclei green

# Display the overlay
plt.figure(figsize=(8, 8))
plt.imshow(overlay)
plt.title(f"Segmented nuclei: {num_cells} cells detected")
plt.axis("off")
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 5. Print results as a markdown table
# ------------------------------------------------------------------
table = f"""
| Input Filename | Thresholding Method | Threshold Value | Number of Cells | Notes |
|:--------------:|:-------------------:|:---------------:|:---------------:|:-----:|
| `{filename}`   | Otsu's method       | {threshold:.2f} | {num_cells}     | Simple grey-level thresholding applied to channel 1 (Hoechst/nuclei). Connected-component labelling used to count individual nuclei. |
"""
display(Markdown(table))
