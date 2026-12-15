"""What one gram of gold is worth in Egyptian pounds, from the world spot price.

Two live numbers, both free and keyless:

  spot price   gold-api.com          XAU in USD per troy ounce
  exchange     open.er-api.com       USD to EGP

The result is the fair value of the metal. A shop adds its own premium, so the
gap between this number and the price on the counter is worth knowing.

    python gold.py
    python gold.py --karat 21 --shop-price 6200
    python gold.py --json
"""

import argparse
import json
import urllib.request

OUNCE_IN_GRAMS = 31.1034768  # one troy ounce, the unit gold is quoted in
KARATS = (24, 21, 18, 14)
SPOT_URL = "https://api.gold-api.com/price/XAU"
FX_URL = "https://open.er-api.com/v6/latest/USD"


def fetch_json(url, timeout=30):
    """GET a URL and return the decoded JSON body."""
    request = urllib.request.Request(url, headers={"User-Agent": "egypt-gold-gram"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def spot_usd_per_ounce():
    """Live gold spot price in USD per troy ounce, with the time it was quoted."""
    data = fetch_json(SPOT_URL)
    return float(data["price"]), data["updatedAt"]


def usd_to_egp():
    """Latest USD to EGP reference rate, with the date it was published."""
    data = fetch_json(FX_URL)
    return float(data["rates"]["EGP"]), data["time_last_update_utc"]


def gram_price_egp(spot_usd_per_oz, usd_egp, karat=24):
    """Price of one gram of gold in EGP for a given karat.

    Pure gold is 24 karat, so 21 karat gold is 21/24 of the pure metal.
    """
    if not 1 <= karat <= 24:
        raise ValueError("karat must be between 1 and 24")
    pure_gram_usd = spot_usd_per_oz / OUNCE_IN_GRAMS
    return pure_gram_usd * (karat / 24) * usd_egp


def premium(shop_price_egp, fair_price_egp):
    """How far a shop price sits above the fair value: (EGP, percent)."""
    if fair_price_egp <= 0:
        raise ValueError("fair price must be positive")
    difference = shop_price_egp - fair_price_egp
    return difference, difference / fair_price_egp * 100


def main():
    parser = argparse.ArgumentParser(description="Gold price per gram in Egyptian pounds.")
    parser.add_argument("--karat", type=int, choices=KARATS, help="show one karat only")
    parser.add_argument("--shop-price", type=float, metavar="EGP", help="a shop's price per gram to compare")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args()

    spot, spot_time = spot_usd_per_ounce()
    rate, rate_time = usd_to_egp()
    karats = [args.karat] if args.karat else list(KARATS)

    result = {
        "spot_usd_per_ounce": spot,
        "spot_quoted_at": spot_time,
        "usd_to_egp": rate,
        "usd_to_egp_published": rate_time,
        "gram_egp": {k: round(gram_price_egp(spot, rate, k), 2) for k in karats},
    }

    if args.shop_price:
        fair = gram_price_egp(spot, rate, args.karat or 21)
        difference, percent = premium(args.shop_price, fair)
        result["shop_price_egp"] = args.shop_price
        result["premium_egp"] = round(difference, 2)
        result["premium_percent"] = round(percent, 1)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    print("Spot price: {:.2f} USD per ounce  (quoted {})".format(spot, spot_time))
    print("USD/EGP:    {:.4f}                 (published {})".format(rate, rate_time))
    print()
    print("{:<8}{:>16}".format("karat", "EGP per gram"))
    for k in karats:
        print("{:<8}{:>16,.2f}".format("{}k".format(k), result["gram_egp"][k]))
    if args.shop_price:
        print()
        print("Shop price: {:>10,.2f} EGP per gram ({}k)".format(args.shop_price, args.karat or 21))
        print("Fair value: {:>10,.2f} EGP per gram".format(fair))
        print("Difference: {:>10,.2f} EGP per gram ({:+.1f}%)".format(difference, percent))
    print()
    print("Fair value of the metal only. Shops add a premium, and making charges")
    print("on jewellery are separate. This is not the price on any counter.")


if __name__ == "__main__":
    main()
