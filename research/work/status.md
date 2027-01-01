# Awaiting review of the living report

Completed 2026-12-31: migration, input comparison, Release tests and paired
validation, timing audit, figures and [report](experiments/00-audit.md).
No algorithm changes.

Completed the [Step 1 historical analysis](experiments/01-dense-small.md)
under the [approved plan](plans/01-dense-small.md). The [repeats](audit/reruns.md)
were approved with LU added alongside small dense Bareiss. All 15 launches
completed. See [Step 1.5 results](experiments/01-5-confirmation.md), particularly
the revised small-dense ranking and the clock discrepancy in round 2.
The [report](../report.md) uses three randomized runs for Bareiss and LU.
Section 4.4 separately compares recursion with all three elimination methods
in the historical run. Step 2 remains on hold pending review.

**Next research question:** How close do the elimination methods get to
cubic scaling on larger dense matrices, and does Bf retain its advantage?
Use existing data first. Present the proposed comparison in plain language
before starting it.
