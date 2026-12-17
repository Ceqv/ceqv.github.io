# boardgame-recommender review

## Fixed
- "Best mechanics" was a bar chart on a truncated axis (7.2 to 8), which exaggerated small differences. Now a dot plot with a dashed all-game mean reference line, the axis labelled as not starting at zero, and a caveat that mechanics are confounded with weight and age.
- Highlight of the picked game's mechanics kept (accent color).
- Light, dark and 420px layouts checked; no console errors.

## Expansion ideas
1. **TOP PICK: "Games like these two" blend.** Pick two or three favourites and get recommendations from the averaged taste vector, with the shared tags explained. Data: existing TidyTuesday details.csv and ratings.csv. Effort S.
2. Hidden gems: games whose rating is far above the model prediction (high residual, few ratings). Data: same files. Effort S.
3. Collaborative layer: ratings.csv only has aggregates, so use BGG ranks over time as a popularity prior. Data: same files. Effort M.
4. Embedding map: 2-D projection of all 4,598 games (TruncatedSVD) with clickable neighbours. Data: same files. Effort M.
5. Weight predictor: predict playtime or complexity from mechanics, then show where a recommendation sits in the "weight" plane. Data: same files. Effort M.
