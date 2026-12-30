I have a 2D multichannel fluorescence microscopy image of some cells that I need to analyse. It has already been loaded
from a TIF file into a NumPy array called `img`, with shape `(501, 667, 4)`. The channels are the last axis, in this order:
- `img[..., 0]`: Nuclei (Hoechst)
- `img[..., 1]`: Tubulin
- `img[..., 2]`: Actin (Phalloidin)
- `img[..., 3]`: YAP/TAZ

The nuclei are bright, roughly round or oval objects on a dark background. Some of them are touching.

Write a Python script that counts the cells in the image. The script should use the nuclear channel to segment and count
the cells, using simple grey-level thresholding. The outputs should consist of an overlay of the segmented cells on the
original image and a table in markdown format containing the following columns:
* Input filename (stored in the variable `filename`)
* Thresholding method used
* Thresholding value used
* Number of cells
* Notes (any additional information that may be useful)

Keep the code as short and as simple as possible and make extensive use of comments to aid in interpretation.
The code will go into a single cell of an existing Jupyter notebook in which `img` and `filename` are already defined.
