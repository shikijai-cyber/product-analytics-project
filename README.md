# Checkout Funnel Lab

A product analytics case study that starts with a conversion question and ends with a decision the product team could test. The repository includes session-level SQL, a reproducible synthetic dataset, a chart and a one-page experiment brief.

![Line chart of the checkout funnel. Among sessions with an item view, 30% of desktop sessions and 13.75% of mobile sessions reached purchase in the synthetic sample.](results/checkout-funnel.png)

## The question

Where are users leaving checkout, and where should a product team investigate first? Compare device segments and distinguish between the step with the most lost sessions and the step with the highest drop-off rate.

### Results from the synthetic scenario

| Segment | Item views | Added to cart | Started checkout | Purchased | View to purchase |
| --- | ---: | ---: | ---: | ---: | ---: |
| All sessions | 400 | 238 | 155 | 81 | 20.25% |
| Desktop | 160 | 111 | 74 | 48 | 30.00% |
| Mobile | 240 | 127 | 81 | 33 | 13.75% |

On mobile, **113 sessions** dropped between item view and add to cart, the largest loss by volume. **48 of 81** mobile checkout starters dropped before purchase, a **59.26%** step drop-off. Mobile checkout is a candidate for investigation because it combines high step drop-off with users who have already entered checkout. The generator deliberately gives each device different continuation probabilities. The measured differences describe the simulation.

Read the [experiment brief and learning tasks](case-study.md) for the missing evidence, proposed test and next commit.

## Reproduce the analysis

On macOS, open **Run Checkout Funnel.command** in Finder to regenerate the CSV and chart, prepare the BigQuery query and open the chart. The launcher supports Python with Matplotlib, including the standard Anaconda installation.

Use Python 3.9 or newer. The analysis uses the Python standard library and SQLite.

```bash
python3 run_funnel.py
```

This generates [results/funnel.csv](results/funnel.csv) from a fixed random seed. To regenerate the chart, install Matplotlib with `python3 -m pip install matplotlib` and run `python3 make_chart.py`.

### Try the real-data extension in BigQuery

```bash
python3 run_funnel.py --bigquery-sql > checkout_bigquery.sql
```

Paste the generated query into the BigQuery editor, set the processing location to **US** and review the scan estimate before running it. It uses Google's [public GA4 ecommerce sample](https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset). The source adapter selects sessions entering from 1 through 30 January 2021 UTC and includes extra partitions around the cohort window. The GA4 export is obfuscated. The numbers and image above are from the local simulation. The BigQuery version is ready for a cloud run and its results are pending.

## How the metrics are defined

- **Unit:** one session. The GA4 adapter combines the pseudonymous user ID and GA session ID and drops rows missing either.
- **Cohort:** sessions with an eligible `view_item`, anchored at their first qualifying view. Device is taken at that view. Ties across device labels are resolved alphabetically.
- **Sequence:** view → cart → checkout → purchase, in the same session and within 30 minutes of the anchor. Each next event must have a strictly later timestamp than its predecessor. Exact duplicate input rows collapse to one. Tied timestamps are excluded when they would be needed to establish ordering.
- **Rates:** every step rate uses sessions reaching the prior step as its denominator. The chart and end-to-end rate use all eligible viewing sessions in each segment. The funnel links session events and can span multiple items within the same session.
