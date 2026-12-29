# Decisions

**Information date.** Valuation inputs come from the April 2025 report and results published by 29 July 2025. Later prices are used only to
report what happened.

**Which offers.** All AMF conformity decisions from January 2014 to December 2026 for cash or exchange offers not filed as squeeze-outs (199). Kept when the text says the buyer
does not intend, or does not plan, to ask for a squeeze-out (39). Two other texts matched the search but not the meaning and were dropped after reading:
SOBOA (the local law has no such procedure) and Altran (a conditional sentence). Lists: `data/offers.csv` (23 used), `data/left_out.csv` (16 not used, with the reason).

**Last day.** The last day of the final acceptance period in the AMF result notice, including the reopening when there was one.

**Offer price.** Less any dividend detached before the last day. Dividends paid after it are added back to the later price, since a holder who kept the share received them.

**Offers above which the share already traded.** Three offers (Foncière des Murs, Financière Marjos, AgroGeneration) are excluded from the count because the share closed more
than 1% above the offer on the last day: nobody had a reason to accept. They stay in `results/summary.json`.

**Rescaled Yahoo prices.** Yahoo rescales old prices after some share issues and special dividends. For Oregé, Générale de Santé and Cegereal the AMF notice says the
buyer bought on the exchange at the offer price, so the median close of the last ten sessions is taken as the offer price.

**Lexibook** uses the Stuttgart quote: Yahoo has no Paris price before 2026. It is one of the five that did not lag the market.

**Horizons.** 1, 5 and 20 sessions were written in the code before the list of offers was complete. The Verallia prices were already known.

**Market move.** STOXX Europe 600, with a beta of 1. A regression per share would add noise on small, rarely traded companies.

**Rebuilt model.** Fitted: sales growth, plan-period capex, depreciation and timing of the first cash flow. Assumed: working capital equal to 2% of new sales. In
perpetuity depreciation equals capex. Fit on the growth table only, so the margin table stays a real check.

**Own-beta check.** Verallia's weekly beta to the CAC 40 from January 2023 to 30 January 2025 is 0.81 (0.43 to 1.19). Put in the report's own formula, it gives a rate of 7.1% (5.7% to 8.5%). Against the STOXX 600 it is also 7.1%, with a wider range (4.8% to 9.5%).

**Tested and not confirmed.** High fixed costs (glass furnaces run day and night) and debt could justify a higher discount rate. The share's own beta does not show it.

**Ceiling.** The share without the offer follows a lognormal path. Assumed: 2% euro interest rate, payment 8 days after the last day, and €0.02 added to the observed premium (one price
step), which raises the ceiling. The value is the median over 28 July to 6 August 2025: after the first result guaranteed the offer, and with at least a week of option left.
