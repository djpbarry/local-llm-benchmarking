# Make sure the loaded image is treated as a NumPy array
img = np.asarray(img)

# Use the filename variable from the notebook; provide a fallback if missing
filename = filename if "filename" in globals() else "unknown.tif"

# Extract the nuclear channel (channel 0 = Hoechst).
# Handles both common orientations: (channels, y, x) and (y, x, channels).
if img.ndim == 3 and img.shape[0] == 4:
    nuclei = img[0]
    rgb = img[:3].transpose(1, 2, 0)   # show first 3 channels as RGB
elif img.ndim == 3 and img.shape[-1] == 4:
    nuclei = img[..., 0]
    rgb = img[..., :3]                  # show first 3 channels as RGB
else:
    nuclei = img
    rgb = np.stack([img, img, img], axis=-1)  # fallback: display as grey

# Normalise the display image to 0-1 for reliable matplotlib rendering
rgb = rgb.astype(float)
if rgb.max() > 0:
    rgb = rgb / rgb.max()

# Simple global grey-level thresholding: Otsu's automatic threshold
threshold = threshold_otsu(nuclei)

# Binary mask: pixels above threshold are considered nuclear material
mask = nuclei > threshold

# Count connected components; each component is treated as one cell
labels, n_cells = label(mask)

# Overlay: show the original image as an RGB composite and draw cell outlines
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)

# Draw yellow contours around each detected cell
for contour in find_contours(labels, level=0.5):
    ax.plot(contour[:, 1], contour[:, 0], color="yellow", linewidth=1)

ax.set_title("Cell segmentation overlay")
ax.axis("off")
plt.show()

# Notes for the markdown table
notes = ("Channel 0 assumed to be Hoechst nuclei; Otsu threshold applied; "
         "connected components counted as cells; first 3 channels shown as RGB.")

# Output the requested markdown table
table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.6g} | {n_cells} | {notes} |
"""
print(table)
