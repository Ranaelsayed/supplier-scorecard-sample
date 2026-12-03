# Supplier Scorecard

A weighted scorecard for supplier reviews: price, lead time, fill rate, quality,
payment terms and responsiveness are normalised to the same 0-100 scale, weighted,
and ranked into preferred / approved / watch / review bands.

Part of a small set of supply-chain and commercial operations tools. All data here is
synthetic: no supplier names and no real figures.

## What it does

- **Normalises every criterion to 0-100** across the supplier set, flipping the direction where lower is better, so days, percentages and cost indices can be added together honestly.
- **Weights** are declared in one dictionary at the top of the script: price 30%, lead time 20%, fill rate 20%, quality 15%, terms 8%, responsiveness 7%.
- **Bands** turn the score into an action: `preferred` 80+, `approved` 65+, `watch` 50+, `review` below 50.
- **Sensitivity pass** re-scores the set with the price weight raised to 40% and reports which suppliers move, so a review can argue about the weighting rather than about a single number.
- **Weakest criterion** of the top supplier is called out, which is the one thing to raise at the next review.

## Run it

```bash
python3 scorecard.py
python3 scorecard.py --sensitivity-price-weight 0.45
```

Python 3 standard library only.

## Sample output

```
Weights: price 30%, lead_time 20%, fill_rate 20%, quality 15%, terms 8%, responsiveness 7%

Rank Supplier    Region          Score       Band  Price   Lead   Fill   Qual
-----------------------------------------------------------------------------
1    SUP-02      Asia             79.5   approved     65     70     97     91
2    SUP-01      Asia             69.5   approved     76     50     75     73
3    SUP-03      Europe           68.3   approved     24     85    100    100
```

## Files

| File | What it is |
| --- | --- |
| `scorecard.py` | the scoring model |
| `suppliers.csv` | one row per supplier with the six criteria |
| `scorecard.csv` | ranked scorecard with the per-criterion scores (generated) |

## Where it comes from

Built from the supplier comparison work I do in medical supplies distribution:
getting distributor price lists in different formats, comparing lead times and
minimum order quantities, and turning the comparison into one recommendation with
reasons instead of a spreadsheet of raw numbers.
