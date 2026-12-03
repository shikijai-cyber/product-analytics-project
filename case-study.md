# Mobile checkout investigation

## Decision memo

The simulated mobile checkout completion rate is **33/81 (40.74%)** versus **48/74 (64.86%)** on desktop. On live data, I would investigate the source of friction by breaking down abandonment by payment method and error reason, checking tracking completeness, and observing a small round of mobile usability sessions.

## Tracking plan

| Event | Fire when | Properties to validate |
| --- | --- | --- |
| `view_item` | The product detail view is ready for the user | Session ID, timestamp, device, item ID |
| `add_to_cart` | The cart confirms the item was added | Session ID, timestamp, item ID, quantity |
| `begin_checkout` | The first checkout screen is available | Session ID, timestamp, cart ID |
| `purchase` | The order service confirms the transaction | Session ID, timestamp, transaction ID, currency |

Use a shared session identity across checkout steps and deduplicate order confirmations by transaction ID in production. For the proposed test, log the assigned variant and record validation or payment errors with standard error codes. Verify the events on mobile and desktop before interpreting a change.

## Test proposal

- **Hypothesis:** a shorter address step helps eligible users complete mobile checkout if usability research identifies address entry as a source of friction.
- **Control and variant:** current address form versus a shorter form with the same required fulfilment fields. Keep payment options and other checkout steps constant.
- **Assignment:** randomly assign eligible mobile users 50/50 at their first eligible checkout start. Keep the assignment stable on repeat visits and use that first checkout start for the outcome window.
- **Primary metric:** share of assigned users who complete a purchase within 30 minutes of that first checkout start. Include all assigned users in the denominator.
- **Guardrail:** monitor address validation errors and payment failures for each arm using consistent denominators.
- **Before launch:** verify assignment and checkout event delivery. Use a measured baseline and agree the minimum worthwhile lift, guardrail limits, sample size and analysis date in advance.
- **Decision:** compare the estimated percentage-point lift, its confidence interval and the guardrails against the thresholds set before launch. Investigate a material assignment imbalance before drawing conclusions.

## Your first three practice commits

1. **Check the denominators.** Recalculate mobile and desktop checkout completion from the counts. Explain why the chart shows a different percentage at the purchased stage.
2. **Stress-test the SQL.** Use `query_funnel` from `run_funnel.py` with a four-event session. Add a duplicate cart, an early purchase and then a purchase more than 30 minutes after the view. Check which events can complete the funnel and explain the strict timestamp rule.
3. **Replace the practice results in a new write-up.** Run the GA4 query and save aggregate results separately. Calculate the mobile–desktop checkout gap, note what missing session IDs and tied timestamps could affect, and write one recommendation with an explicit evidence gap.

## Show what you learned

Record one metric definition you changed, one data-quality check you added, and one decision the analysis supports. Use these three points in your interview walkthrough.
