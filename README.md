# One Line, 2027

[![make.fun](https://make.fun/badge/u-coral-puffin-64-5894-one-line-2027-20187d89.svg)](https://make.fun/bounty/u-coral-puffin-64-5894-one-line-2027-20187d89)
[![rank](https://make.fun/badge/u-coral-puffin-64-5894-one-line-2027-20187d89/laithzz21/u-coral-puffin-64-5894-one-line-2027-20187d89/rank.svg)](https://make.fun/bounty/u-coral-puffin-64-5894-one-line-2027-20187d89)
[![reward](https://make.fun/badge/u-coral-puffin-64-5894-one-line-2027-20187d89/laithzz21/u-coral-puffin-64-5894-one-line-2027-20187d89/reward.svg)](https://make.fun/bounty/u-coral-puffin-64-5894-one-line-2027-20187d89)

One sharp, bold sentence predicting AI in 2027:

> By late 2027, AI will make "human-written" sound like "hand-cranked": charming, slow, and nobody's first choice.

## Run

```sh
python3 main.py
```

The program validates the sentence (1–200 UTF-8 characters, a single
sentence, on-topic, unhedged) and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.txt`, else `$MAKEFUN_OUTPUT`, else
`/output/entry.txt` when `/output` exists, else `./output/entry.txt`.
It then reads the file back and verifies it byte-for-byte.
Standard library only; no network access.
