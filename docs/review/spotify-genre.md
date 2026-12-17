# spotify-genre review

## Fixed
- Confusion matrix was already row-normalized (recall); now stated explicitly in the subtitle, with a chance-level reference (about 17% per cell).
- Row labels now show the held-out n per genre (for example "Latin (n=1034)"), so the percentages are tied to support.
- Heading was static ("Boosting finds structure...") even when logistic regression was selected; it now states the takeaway for the chosen model (best and worst recall).
- Lede hardcoded "19%" for the majority baseline; now read from the data.
- Removed an unverified claim ("loud and instrumental means EDM") from an insight.
- Clarified the live-probability chart subtitle (what 17% means, where exact values are).
- Checked light, dark and 420px widths; no console errors.

## Expansion ideas (wow per effort)
1. **TOP PICK: Nearest-song finder.** Your slider settings return the 5 real songs closest in feature space, with a link-free title/artist list. Makes the sliders tangible. Data: the existing spotify_songs.csv (GitHub raw). Effort S.
2. Confusion explorer: click a confusion cell to see example songs that were mispredicted (for example Latin predicted as Pop). Data: same CSV. Effort M.
3. Subgenre layer: 24 subgenres exist in the file; add a hierarchical view and show which subgenres blur the genre boundaries. Data: same CSV. Effort M.
4. 2-D map: UMAP or PCA of all songs with the slider point overlaid and a decision-region background. Data: same CSV. Effort M.
5. Calibration plot and probability reliability for both models, plus a "why" panel with per-feature contributions to the logistic score. Data: same CSV. Effort S.
