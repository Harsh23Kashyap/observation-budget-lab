# First execution failure and bounded correction

The first execution stopped before saving any run outputs because the mathematically zero High|state0 probability at the lower endpoint was a tiny negative floating-point value (v computed just above1). The original probability-range assertion rejected it. The following analyzer failed because no output file existed; both logs are retained privately. No aggregate outcomes were inspected.

Correction before the complete execution: assert the unrounded probability lies in[-1e-12,1+1e-12], then clip only that checked floating-point residual to[0,1]. No policy, noise, environment, seed or endpoint changes. The independent validator must check this tolerance and Bayes plausibility. Do not treat arbitrary invalid probabilities as valid by clipping.
