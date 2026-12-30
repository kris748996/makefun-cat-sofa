[![make.fun](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/kris748996/makefun-cat-sofa/rank.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/kris748996/makefun-cat-sofa/reward.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)

# The Cat Who Definitely Didn't

One image, no captions: an orange cat sits beside the sofa with his paws
pressed neatly together, tail wrapped tidily around his feet, enormous eyes
gazing up and away in an expression of complete, blameless innocence.

The sofa, meanwhile, tells the truth. The armrest nearest him is torn open
with stuffing bursting out and fabric flaps peeling back. Curved claw marks
rake across both back cushions and the seat. The seat cushion sags in a
cat-shaped dent with stray orange hairs left in it. A throw cushion lies
toppled against the front of the sofa, also clawed, stuffing escaping one
corner. A trail of stuffing puffs leads across the rug from the wreckage
straight to the suspect — and one last puff is still stuck to the side of
his head, with a matching wisp caught on his paw.

He definitely didn't do it. The evidence merely disagrees.

## Composition

- **Foreground left:** the cat, big and front-facing so the innocent face
  reads instantly at thumbnail size — huge white eyes with pupils pushed
  up-left ("who, me?"), raised brows, tiny prim mouth, blush, whiskers
  fanned wide, front paws together like a choirboy.
- **Center-right:** a teal two-seat sofa (teal against the orange cat so
  both pop). The far armrest is intact as a control group; the near one is
  shredded. Evidence is layered from loud (bursting stuffing) to quiet
  (dent, hairs, thread) so it rewards a second look.
- **Setting:** warm cream wall, wood floor, red rug, floor lamp and a
  landscape picture — an ordinary living room, which is what makes the
  crime scene funny. Flat illustration, bold shapes, no text anywhere.

## How it's drawn

`main.py` is pure Python 3 standard library — no Pillow, no external
assets, no network. It implements a small raster canvas (filled rects,
rounded rects, ellipses, scanline polygons, thick lines and arcs) and
paints the scene shape by shape: room, sofa, evidence, cat. The toppled
cushion is a rotated superellipse so it reads as a puffy square. The scene
is rendered at 2x (2400x1800) and box-downsampled to 1200x900 for smooth
edges, then encoded as a PNG by hand with `zlib` and `struct`.

## Run

```sh
python3 main.py
```

Writes the image to `/output/entry.png` (creating the directory if
needed), falling back to `./entry.png` next to the script if `/output`
is not writable.
In the sandbox the entry writes `/output/entry.png`; the preview copy beside the script is best-effort only and is skipped if the repo is read-only.

## License

MIT — see `LICENSE`.
