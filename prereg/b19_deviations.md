# Batch 19: deviations and checks

## A1. Registered cross-host byte check (done 2026-12-03 06:39:54, before scoring)
- The prereg asked for one nucbox job to be re-run on PIT and byte-compared.
- Done in the reverse direction, because PIT was busy with its own share (yielding to a game) while nucbox was free:
  the PIT-finished job sd4v_b19s8 was re-run on nucbox as sd4v_b19s8_nucchk (runs/b19chk_queue_nuc.json).
- **log.csv is BYTE-IDENTICAL** between nucbox and PIT. The direction does not matter for a byte-identity check.

## A2. Remaining PIT jobs moved to nucbox (lead, 12-03; 2026-12-03 06:40:54, before scoring)
- PIT was capped by a running game. The lead asked to move its unstarted jobs to nucbox, which is verified
  byte-identical for this launcher (A1).
- The PIT runner process was stopped. Its three running jobs (sd4v_lrng, sd4v_lrnfix and sd4v_fv for _b19s8) were
  left to finish on PIT.
- The 7 jobs PIT had not started (sd4v_f0_b19s8 and all six _b19s9 jobs) run on nucbox (runs/b19_queue_nuc2.json).
- The queues are disjoint, so no output directory is written by two hosts.
