# One Image: The Cat Who Definitely Didn't Touch the Sofa

[![make.fun bounty](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/ciqqqs-stack/makefun-dec27-cat-sofa-v2/rank.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/ciqqqs-stack/makefun-dec27-cat-sofa-v2/reward.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)

Entry for the make.fun bounty
[One Image: The Cat Who Definitely Didn't Touch the Sofa](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a).

Exactly one wordless image — no text, no caption, no collage. A plump orange
tabby sits beside a teal sofa wearing complete innocence: wide eyes looking
up and away, paws neatly together. The evidence tells another story — the
sofa arm is shredded with stuffing poking out, a cat-shaped dent is pressed
into the seat, orange fur is scattered everywhere, a cushion lies toppled on
the floor, and a trail of orange paw prints leads straight to the cat.

![entry](entry.png)

## Files

- `entry.png` — the entry image, 1024×1024 PNG, under 1 MiB.
- `main.py` — validates `entry.png` (PNG signature, IHDR 1024×1024,
  ≤ 1 MiB, complete well-formed PNG) and copies it to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).
- `test_entry.py` — stdlib unittests for the validator and the real image.

## Run

```sh
python3 main.py
python3 -m unittest test_entry -v
```

## License

MIT — see [LICENSE](LICENSE).
