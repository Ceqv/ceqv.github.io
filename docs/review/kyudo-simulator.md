# kyudo-simulator review

## Fixed
- Heatmap now smoothed (zsmooth) instead of showing 1 cm blocky cells; the hit-rate landscape reads as a surface.
- Verified light and dark, no console errors; axes, titles and tables were already in place. Mobile unverified (headless min width).
- Not changed: in dark mode the black outer target rings blend into the background; the plot works but a light outline would help.

## Expansion ideas (wow per effort)
1. **TOP PICK: Click-to-aim "shoot your own session".** Click the target to place real arrows (or paste coordinates), and the MLE panel fits your actual bias and spread with intervals, plus a "what to fix first" verdict. Turns the simulator into a practice tool. Data: user input, simulation. Effort M.
2. Shoot-down / tournament simulator: probability of surviving elimination rounds (4 arrows per round, hit-count cutoffs) by hit probability. Data: simulation. Effort S.
3. Sequential Bayesian updating of (bias, sigma) after every arrow, animated posterior ellipse shrinking. Effort M.
4. Correlated error model (form drift between arrows, AR(1) in bias) and test whether the isotropic MLE detects it. Effort M.
5. Tekichu rate vs distance and target size (kasumi-mato 36 cm at 28 m vs enteki 100 cm at 60 m) comparison. Data: simulation. Effort S.
