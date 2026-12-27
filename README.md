# The Cat Who Definitely Didn't Touch the Sofa

[![make.fun](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/dian566/cat-sofa-innocent-dec27/rank.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/dian566/cat-sofa-innocent-dec27/reward.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github)

An entry for the make.fun bounty
[One Image: The Cat Who Definitely Didn't Touch the Sofa](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github):
a single square image of an utterly innocent cat posed in front of a
completely destroyed sofa — stuffing everywhere, armrest shredded,
and not a trace of remorse on the suspect's face. No caption needed;
the alibi is the joke.

## Run

```sh
python3 main.py
```

`main.py` reads `cat.jpg` next to it, validates that it is a real
JPEG (SOI/EOI markers, start-of-frame dimensions) within the gate —
square, at most 1024x1024, at most 1 MiB — then copies it
byte-for-byte to `/output/entry.png` and verifies the copy by reading
it back and comparing bytes (printing its SHA-256 for the record).
