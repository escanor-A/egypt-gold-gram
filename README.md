# Egypt gold gram

What one gram of gold is worth in Egyptian pounds, right now, worked out from the world spot price and the dollar rate.

```bash
python gold.py
```

```
Spot price: 3709.89 USD per ounce  (quoted 2026-12-15T17:55:03Z)
USD/EGP:    54.2577                 (published Tue, 15 Dec 2026 00:02:31 +0000)

karat       EGP per gram
24k             6,471.63
21k             5,662.67
18k             4,853.72
14k             3,775.12
```

## The problem

Gold is quoted in dollars per troy ounce, sold in Egypt in pounds per gram, and the two are never shown together. So when someone is offered a gram of 21 karat at a shop, there is no quick way to tell how far that price sits above the value of the metal itself.

This tool gives the fair value of the metal, and with `--shop-price` it tells you the gap:

```bash
python gold.py --karat 21 --shop-price 6200
```

```
Shop price:   6,200.00 EGP per gram (21k)
Fair value:   5,662.67 EGP per gram
Difference:     537.33 EGP per gram (+9.5%)
```

## Where the numbers come from

| Number | Source | Live |
|---|---|---|
| Gold spot, USD per troy ounce | [gold-api.com](https://gold-api.com/) (`/price/XAU`) | yes, quoted timestamp printed |
| USD to EGP | [open.er-api.com](https://www.exchangerate-api.com/docs/free) (`/v6/latest/USD`) | yes, publication date printed |

Both are free and need no key. Nothing is cached and nothing is invented: if either source is down, the script stops with the HTTP error instead of printing a made-up price.

## The arithmetic

Gold is quoted per **troy ounce**, which is 31.1034768 grams, and karat is a fraction of pure gold:

```
pure gram in USD   = spot per ounce / 31.1034768
gram at karat k    = pure gram in USD * (k / 24) * USD_EGP
```

21 karat is 21/24 of pure gold, which is why it is 0.875 of the 24 karat number.

## What this is not

- **Not the price on the counter.** A shop price includes its margin, and jewellery adds a separate making charge. The gap this tool prints is exactly that margin, not a mistake.
- **Not a live tick.** The exchange rate is a daily reference rate published by the API provider, not an intraday market quote, so the EGP numbers move once a day from that side.
- **Not investment advice,** and not a price for buying or selling anything.

## Run it

Python 3.8 or newer, no packages.

```bash
git clone https://github.com/escanor-A/egypt-gold-gram.git
cd egypt-gold-gram
python gold.py
python gold.py --karat 21 --shop-price 6200
python gold.py --json
```

## Tests

```bash
python -m unittest -v test_gold
```

The tests cover the ounce-to-gram conversion, the karat fraction, a rejected karat, and the premium maths in both directions. They need no network.

## Layout

```
gold.py        fetch the two numbers, convert, print
test_gold.py   unit tests for the maths
```

## Licence

MIT.
