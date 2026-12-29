# Verallia: what a cash offer hides

In August 2025 Verallia shareholders could sell to their largest owner for €28.30 in cash. The share traded at €28.26, and the
independent expert's central value was higher than the offer. **Was the share worth €28 without the offer, and what would have to be wrong
in the expert's number?** Everything is answered with documents and prices available on 13 August 2025, the last day to accept.

## Answer

- **The price said "offer", not "company".** Until the last day, each holder owned a free put option: the right to sell at €28.30.
  Three estimates, below, put the share without the offer at **€24 to €26**, 9% to 15% under the screen price.
- **What happened:** €29.00 the next day, then €25.64 two sessions later and €23.80 after 20 sessions.
- **The expert's value leans on the profit margin more than on the discount rate.** The report assumes a long-term EBITDA margin of 27%. The
  2016-2024 average in the same report is 24%. Putting 24% in the model gives about €24, against €31.70 published (the offer is €30 on that basis, before the €1.70 dividend). To get the same
  effect from the discount rate, it would have to go from 8.8% to 9.9%.
- **It is not a rule for every offer.** In 20 comparable French offers, 15 shares lagged the market in the first five sessions,
  but by 1.7% in the median case, and after 20 sessions only 10 of 20 did.

![Verallia price, and 20 offers five sessions after the last day](results/figure.png)

## 1. The share without the offer

The buyer said it would not force out the remaining shareholders, so anyone who did not accept kept a listed share with no floor under it.

| Estimate, using data up to 13 August 2025 | € per share |
|---|---|
| Highest value consistent with a price stuck at the offer | 25.2 (24.3 to 26.1) |
| Price before the offer rumours, less the dividend, moved with the European market | 25.7 |
| Same, starting from the average price of the 20 previous sessions | 23.9 |
| **Market price, last day to accept** | **28.26** |

The first line works like this. With the offer open, a share is worth €28.30 plus a call option on the share without the offer: if the share
turned out to be worth more, the holder would keep it. The market paid almost nothing above €28.30, so that call was almost worthless, and
the share without the offer had to be well below €28.30. The range is for a volatility 25% below and above the 37% seen before the offer.

## 2. Inside the expert's value

The report gives two sensitivity tables but not the yearly business plan. I rebuilt the discounted cash flow model by fitting four plan numbers on one table, then
checked it on the other: the average error is €0.23 per share on 20 values it had not seen.

| Change needed to bring the value down to the offer (€30 before the €1.70 dividend) | Report | Needed |
|---|---|---|
| Discount rate | 8.8% | 9.04% |
| Long-term EBITDA margin | 27.0% | 26.3% |
| Long-term growth | 2.0% | 1.7% |

A quarter of a point on the rate is enough to erase the gap, so my first suspect was the rate. The evidence points elsewhere: at 8.8% the
rate is 0.1 point above the one used by the buyer's banks, and Verallia's own share moved less with the market than the report assumes, which
points to 7.1%, not to more. That check is imprecise: 5.7% to 8.5% against the CAC 40, 4.8% to 9.5% against the STOXX 600, so it does not rule out 9%.
The margin is what stands out: 3 points above its nine-year average, while the first half of 2025, published on 29 July, came in at 20.4% against 24.4% a year earlier.

## 3. Does the pattern repeat?

I read the 199 French offer decisions since 2014 that are not filed as squeeze-outs. In 39 the buyer states it does not intend to force out the other shareholders. 23 were paid in cash and have
prices; in 20 of them the share closed no more than 1% above the offer on the last day.

<!-- table:start -->
| Sessions after the last day | Shares that lagged the market | Median gap to the offer, less market move | Chance of this many by luck |
|---|---|---|---|
| 1 | 14 of 20 | -1.7% | 6% |
| 5 | 15 of 20 | -1.7% | 2% |
| 20 | 10 of 20 | +0.4% | 59% |
<!-- table:end -->

The largest falls in five sessions: Olympique Lyonnais -32%, Fnac Darty -15%, Altamir -14%. But keeping the share is also
a bet on what the new owner does. CFI, an emptied company bought at €1.06, traded at 14 times the offer 20 sessions later.

## Limits

- **One company and one decision.** Being right on Verallia does not validate the method.
- **Small and incomplete sample.** 12 of the 39 offers have no free price history, probably because most of these companies left the exchange. A later, higher
  buyout is one way to leave, so the missing cases may be better than the ones shown.
- **Three horizons were tested**, so the 2% at five sessions is weaker than it looks.
- **The rebuild is not the expert's model.** The fitted plan numbers are one set among several that fit. The ten best give the same answers within about €0.40.
- **The pre-rumour price may not be neutral.** The share had gained 20% in the ten sessions before 30 January 2025, the reference date used in the offer
  documents. That is why the table also shows the 20-session average.
- **The ceiling assumes pre-offer volatility**, and that the closing price is not distorted by the buyer's own purchases.

## Sources and run

Verallia's [response document](https://www.verallia.com/wp-content/uploads/2025/04/Projet_note_reponse_offre_BWGI_20250428.pdf), which contains the report by Ledouble (25 April 2025); offer decisions and results from the
[AMF database](https://bdif.amf-france.org) (notice numbers in `data/offers.csv` and `data/left_out.csv`); prices from Yahoo Finance, downloaded at run time and not stored here.
Choices are explained in [DECISIONS.md](DECISIONS.md). This is a study, not investment advice.

```
pip install -r requirements.txt
python src/run.py      # rebuilds every number and the figure, about 10 seconds
python -m pytest -q
```
