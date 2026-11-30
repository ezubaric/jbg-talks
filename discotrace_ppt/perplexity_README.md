# Recreated cross-perplexity heatmaps

`perplexity_values.csv` contains the 162 numbers printed in the two embedded PowerPoint heatmaps. They were transcribed from the rendered figures to one decimal place; the underlying experiment data and original plotting code were not available.

Run `python rebuild_perplexity.py` with `pandas` and `plotnine` installed. The script exports separate human and Haiku 4.5 heatmaps with the **same** palette, legend breaks, and fixed color limits (5–66). A logarithmic color mapping gives the lower human values more visual separation while retaining a single comparable scale. The legend labels numeric perplexity values and identifies the log color scale. Rows are training communities; columns are evaluated communities. The CSV is the editable source for correcting any transcription errors.
