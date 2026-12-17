# What are the odds a nuke lands on your part of Denmark?

A pin-drop risk map. For any point in Denmark it computes the chance of being inside a chosen nuclear
effect (fireball, 20/5/1 psi blast, third-degree burns, optional fallout plume) if NATO and Russia go
nuclear, and the yearly chance once that is multiplied by a chance of the war itself.

* `targets.py`: 21 hand-picked public sites (air bases, naval bases, barracks, radars, ports, refineries,
  cities) and my **made-up** hit probabilities for three scenarios (warning shot, military strikes, all-out).
* `build.py`: downloads kommune borders (GitHub) and population + road deaths (Statistics Denmark API),
  rasterises Denmark into ~17,000 cells of ~1.6 km, and writes `../data/map.json`. The risk model runs
  live in the browser; `risk_at()` mirrors it.

```bash
pip install numpy pandas shapely
python3 projects/nuke-risk-map/analysis/build.py
```

## Findings (default settings: 0.38%/yr war, 5 psi, 60/30/10 scenario mix, 10/100/300 kt)
* Slagelse town is ~2 km from Antvorskov Barracks: 12% chance of being in a blast zone if war breaks out, about 1 in 2,200 per year.
* Central Copenhagen: 22% if war, about 1 in 1,200 per year. København and Frederiksberg have the highest kommune averages (~7%).
* The single worst spot is next to Skrydstrup Air Base (31% if war).
* 74 of 98 kommuner, holding 57% of Danes, are entirely outside every blast zone. The furthest spot from any target is on Djursland (Norddjurs), ~100 km away.
* For scale, the real 2021–25 road-death risk is about 1 in 82,000 per year.

Effect radii: Glasstone & Dolan (1977) cube-root scaling for an optimum-height airburst.
These are toy numbers for curiosity. Nobody publishes real targeting plans.
