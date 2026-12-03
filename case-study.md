# Checkout funnel investigation

## Decision memo

In the synthetic run, mobile checkout completion was **33/81 (40.74%)**, compared with **48/74 (64.86%)** on desktop. In the public GA4 sample, mobile completion was **279/515 (54.17%)**, compared with **364/730 (49.86%)** on desktop. This changed my first investigation. The public sample showed the largest loss at item view to add to cart, so I would check those two events and compare the segment mix by source or product category before prioritising any checkout redesign. [Saved GA4 results](results/ga4-funnel.csv)

## Tracking plan

| Event | Fire when | Properties to validate |
| --- | --- | --- |
| `view_item` | The product detail view is ready for the user | Session ID, timestamp, device, item ID |
| `add_to_cart` | The cart confirms the item was added | Session ID, timestamp, item ID, quantity |
| `begin_checkout` | The first checkout screen is available | Session ID, timestamp, cart ID |
| `purchase` | The order service confirms the transaction | Session ID, timestamp, transaction ID, currency |

Use a shared session identity across checkout steps and deduplicate order confirmations by transaction ID in production. For the proposed test, log the assigned variant and record validation or payment errors with standard error codes. Verify the events on mobile and desktop before interpreting a change.

## Example test for the synthetic scenario

This example follows the simulation’s mobile checkout question. I would run the proposed address test only if usability research identifies friction at address entry.

- **Hypothesis:** a shorter address step helps eligible users complete mobile checkout if usability research identifies address entry as a source of friction.
- **Control and variant:** current address form versus a shorter form with the same required fulfilment fields. Keep payment options and other checkout steps constant.
- **Assignment:** randomly assign eligible mobile users 50/50 at their first eligible checkout start. Keep the assignment stable on repeat visits and use that first checkout start for the outcome window.
- **Primary metric:** share of assigned users who complete a purchase within 30 minutes of that first checkout start. Include all assigned users in the denominator.
- **Guardrail:** monitor address validation errors and payment failures for each arm using consistent denominators.
- **Before launch:** verify assignment and checkout event delivery. Use a measured baseline and agree the minimum worthwhile lift, guardrail limits, sample size and analysis date in advance.
- **Decision:** compare the estimated percentage-point lift, its confidence interval and the guardrails against the thresholds set before launch. Investigate a material assignment imbalance before drawing conclusions.

## Your first three practice commits

1. **Check the denominators.** Recalculate mobile and desktop checkout completion from the counts. Compare it with purchase as a share of every session that viewed an item. Explain which metric you would use to evaluate a checkout change.
2. **Stress-test the SQL.** Use `query_funnel` from `run_funnel.py` with a four-event session. Add a duplicate cart, an early purchase and then a purchase more than 30 minutes after the view. Check which events can complete the funnel and explain the strict timestamp rule.
3. **Test one assumption on the GA4 sample.** Compare the 30-minute funnel with a shorter window. Check whether the stage ranking or device gap changes. Save the new aggregate separately, and document the cutoff, date range and any data-quality concerns.

## Show what you learned

Record one metric definition you changed, one data-quality check you added, and one decision the analysis supports. Use these three points in your interview walkthrough.
