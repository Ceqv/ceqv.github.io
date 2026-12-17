# julekalender-history review

## Fixed
- "Which themes go together" is now normalised: Jaccard by default (lift and raw counts selectable), diagonal masked, theme totals in the axis labels, colour bar, one-line legend per measure, hover shows count + Jaccard + lift. Title is computed (currently: magic and family travel together most, Jaccard 0.43). build.py also exports jaccard/lift matrices.
- Decade heatmap: column labels show n per decade, new toggle for share-of-decade (decades differ 1 to 10 calendars, so counts alone mislead); takeaway title.
- "No comedies in the modern era": checked. 9 of 24 calendars before 2008 have my comedy tag, 0 of 11 from 2011 (Fisher p = 0.03, but cut chosen post hoc). It is a real pattern in these tags, not necessarily in the world: the tags are my own, modern entries are fantasy/family series tagged by genre, and the set is a selection with missing years. Added an honest insight callout; stats written by build.py (comedy_test).
- Table no longer cut off after 5 rows (max-height 560px); ranking chart got a takeaway title.

## Ideas (wow per effort)
1. TOP PICK: Test the comedy gap properly: add 20+ verified missing calendars (and a second independent tagger or keyword-rule tagging from synopses), then bootstrap over calendars to see whether comedy decline survives. Why: turns the owner's observation into a defensible result. Source: lex.dk/kb.dk lists (curated). Effort M-L.
2. Tag-free text model: replace my tags with themes learned (NMF/topic model) from Danish Wikipedia plot summaries fetched at build time if reachable, else from a larger hand-written 150-word synopsis set; removes the "my own tags" objection. Source: curated + sklearn. Effort M.
3. Network view: calendars as nodes, edges by shared tags/series (Alletiders, Tinka, Valdes Jul); series-lineage explorer. Simulation-free, pure Plotly scatter. Effort S.
4. "Predict the next calendar" toy: logistic model on decade + channel to give probabilities of each theme for 2026-2030, with honest wide intervals. Effort S.
5. Audience context: overlay StatBank (api.statbank.dk) TV-viewing/media-habit tables on the timeline. Effort M.
