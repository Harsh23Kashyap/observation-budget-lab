# Noisy feedback changes the cost of learning

This is an authored binary simulation inspired by Pan, Zhao, Tambe and Chen's *Learning to Persuade a Biased Receiver*. It is not a human study or a new regret theorem.

At 15% independent corruption of observed high-signal actions, fixed-five-majority safe exploration has mean conditional expected sender regret107.842 versus290.136 for ordinary safe exploration over2048physicalrounds. The registered paired difference is−182.293, finite-scenario bootstrap95%interval[−258.023,−113.562]. This is a resampling interval for12authored environments, not a claim about human populations. Across384pairedruns:198wins,177losses,9ties; mean improvement is not a guarantee of improvement on each seed.

The cost matters: on clean feedback, majority repetition has mean regret20.476 versus4.570. At15%noise, the true parameter is outside the final interval in261/384majority runs, versus314/384ordinary-safe runs. Five repetitions do not make the interval a valid statistical confidence interval. The method merely reduces some corrupt updates at a fixed cost. No noise-aware tuning was performed.

All3456runs/7077888physicalrounds were independently replayed, including physical state/signal generation, corrupt observations, policy updates, expected regret, actual reward, checkpoints, final exclusions and2000scenario-bootstrapdraws. The primary endpoint counts all waits and repeated observations. First endpoint-roundoff failure and no-output analyzer failure remain documented in NUMERICAL-NOTE.md; no first results were overwritten.

The secondary binary-labelled reference uses a width stop after11informativeupdates, not the paper’s fixed22-comparisonquota. See IMPLEMENTATION-DEVIATION.md. Its results are retained and labelled midpoint reference; the primary safe-versus-majority comparison is unaffected.
