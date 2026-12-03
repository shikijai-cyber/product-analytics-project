# Checkout Funnel Lab

A product analytics case study that uses the same funnel definition on a synthetic practice dataset and Google's public, obfuscated GA4 ecommerce sample.

![GA4 chart comparing desktop and mobile step conversion. About 18% of viewing sessions added to cart on each device. Among checkout starters, 54.2% of mobile sessions and 49.9% of desktop sessions purchased.](results/ga4-checkout-funnel.png)

## The question

Where are users leaving checkout, and where should a product team investigate first? Compare device segments and distinguish between the step with the most lost sessions and the step with the highest drop-off rate.

## Results from BigQuery

The query returned **22,535 eligible sessions** from 1–30 January 2021 UTC. Of those, **659 purchased** after completing the ordered funnel within 30 minutes.

| Device | Sessions with an item view | Added to cart | Started checkout | Purchased | Checkout to purchase | View to purchase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All devices | 22,535 | 4,077 | 1,277 | 659 | 51.61% | 2.92% |
| Desktop | 13,106 | 2,359 | 730 | 364 | 49.86% | 2.78% |
| Mobile | 8,883 | 1,627 | 515 | 279 | 54.17% | 3.14% |
| Tablet | 546 | 91 | 32 | 16 | 50.00% | 2.93% |

The largest loss by volume and step drop-off rate was **view to cart**, where **18,458 sessions (81.91%)** dropped. Mobile checkout completion was **4.31 percentage points higher** than desktop in this sample. I would start by checking product-view and add-to-cart tracking and segmenting the gap by traffic source or product category before proposing a change. These are descriptive results from an obfuscated sample and any device comparison may reflect differences in traffic or session composition. [Aggregate CSV](results/ga4-funnel.csv) · [Google dataset documentation](https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset)

### Results from the synthetic scenario

| Segment | Sessions with an item view | Added to cart | Started checkout | Purchased | View to purchase |
| --- | ---: | ---: | ---: | ---: | ---: |
| All sessions | 400 | 238 | 155 | 81 | 20.25% |
| Desktop | 160 | 111 | 74 | 48 | 30.00% |
| Mobile | 240 | 127 | 81 | 33 | 13.75% |

In the simulation, mobile checkout completion trailed desktop by **24.12 percentage points**. The generator deliberately gives each device different continuation probabilities. Running the same funnel on the GA4 sample changed the direction of the device gap and the step I would investigate first. [Synthetic chart](results/checkout-funnel.png)

Read the [experiment brief and learning tasks](case-study.md) for the missing evidence, proposed test and next commit.

## Reproduce the analysis

On macOS, open **Run Checkout Funnel.command** in Finder to regenerate the synthetic CSV, rebuild both charts, prepare the BigQuery query and open the GA4 chart. The launcher supports Python with Matplotlib, including the standard Anaconda installation.

Use Python 3.9 or newer. The analysis uses the Python standard library and SQLite.

```bash
python3 run_funnel.py
```

This generates [the synthetic CSV](results/funnel.csv) from a fixed random seed. To regenerate the charts, install Matplotlib with `python3 -m pip install matplotlib`, then run `python3 make_chart.py` for the simulation or `python3 make_chart.py --ga4` for the saved BigQuery results.

### Try the real-data extension in BigQuery

```bash
python3 run_funnel.py --bigquery-sql > checkout_bigquery.sql
```

Paste the generated query into the BigQuery editor, use the **US** processing location and review the scan estimate. The source adapter includes extra partitions around the cohort window so it can observe follow-up events near the date boundary. Save any revised BigQuery results separately or replace the GA4 CSV if you want to regenerate the figures.

## How the metrics are defined

- **Unit:** one session. The GA4 adapter combines the pseudonymous user ID and GA session ID and drops rows missing either.
- **Cohort:** sessions with an eligible `view_item`, anchored at their first qualifying view. Device is taken at that view. Ties across device labels are resolved alphabetically.
- **Sequence:** view → cart → checkout → purchase, in the same session and within 30 minutes of the anchor. Each next event must have a strictly later timestamp than its predecessor. Exact duplicate input rows collapse to one. Tied timestamps are excluded when they would be needed to establish ordering.
- **Rates:** each step rate, including the GA4 chart, uses sessions reaching the prior step as its denominator. The synthetic chart and end-to-end rate use all eligible viewing sessions in each segment. The funnel links session events and can span multiple items within the same session.
