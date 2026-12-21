# Slum cooking

A hidden recipe page at **https://ceqv.github.io/slum-cooking/**. It is not listed on the homepage and asks search
engines not to index it, so only people with the link find it.

## Add a video
The easiest way: put a vertical `.mp4` (compressed to a few MB) in `videos/` and set the recipe's `"video"` field
to its path, e.g. `"videos/kebab-omelette.mp4"`, plus an optional `"poster"` image. A `"video"` wins over `"youtube"`.

Or upload the dish as a YouTube Short, copy its link and paste it into the `"youtube"` field of that recipe in
[`recipes.json`](recipes.json). Any of these forms work:

```
https://youtube.com/shorts/AbCdEfGhIjK
https://www.youtube.com/watch?v=AbCdEfGhIjK
https://youtu.be/AbCdEfGhIjK
```

A recipe with an empty `"youtube"` shows a "Video coming soon" card instead.

## Add or edit a recipe
Each recipe in `recipes.json` has `slug` (used in the link, e.g. `/slum-cooking/#kebab-omelette`), `title`,
`tagline`, `time`, `serves`, `tags`, `ingredients`, `steps` and an optional `tip`. Add a new object to the list
and it appears in the picker and search automatically.
