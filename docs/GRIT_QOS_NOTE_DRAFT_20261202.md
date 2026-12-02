# Draft note to GRIT (not sent — Adrian to review and send)

To: Michael Colee (GRIT research computing)
Subject: Using --qos=normal on preemptable_nodes?

Hi Michael,

I run many small, independent Slurm array jobs on GRIT (Bayesian model checks for a kelp-forest paper: 2–4 cores each, a few hours to a few days). Under grit_normal I'm capped at 300 cores and 1200 GB, and I hit that cap regularly. When I'm at the cap, my ssh sessions also start getting locked out.

`sacctmgr` shows that my association also allows QOS `normal`, which has no per-user limit. Before I use it I want to check with you:

1. Is it acceptable for me to submit to `preemptable_nodes` with `--qos=normal`, so that I can use idle lab nodes (sequoia, striker, apple, pumpkin) without counting against the 300-core cap? My jobs are fine with being preempted and requeued.
2. If not, is there an intended route for occasional bursts above 300 cores (a temporary limit increase, or a different QOS)?
3. Is the ssh lock-out at the core cap expected? Is there a way to keep login access while I'm at the limit?

I don't want to take resources that other groups are counting on, so tell me what's appropriate.

Thanks,
Adrian
