# Observation Budget Lab

A source-bound noisy-action-feedback extension to Pan, Zhao, Tambe and Chen's *Learning to Persuade a Biased Receiver* (NeurIPS2026).

[Interactive inspector](https://harsh23kashyap.github.io/observation-budget-lab/) · [Findings](FINDINGS.md) · [Prospective protocol](PROTOCOL.md) · [Paper notes](PAPER_NOTES.md)

The question: does repeating an informative observation five times help binary safe exploration when the learner sometimes sees a flipped action? Every waiting and repeated round counts against the same2048-round budget.

At15%observation noise, fixed-five-majority lowers mean conditional expected sender regret from290.136 to107.842 over12authored environments and32pairedseeds. Registered difference−182.293, finite-scenario bootstrap interval[−258.023,−113.562]. There are198pairedwins,177losses,9ties. This does not establish consistent improvement or a new guarantee. On clean observations regret rises from4.570 to20.476. At15%noise the repeated rule still excludes the true parameter in261/384runs. These maintained intervals are not valid statistical confidence sets.

## Reproduce

Python3.14standard library; no model/API/dependency install required.

```sh
python3 study/validate.py
python3 study/project_site.py
node --check website/app.js
python3 -m http.server 4418 --directory website
```

The independent validator replays all3456runs/7077888physicalrounds from fixed seeds using a separately written state machine, checks all outcomes and2000bootstrapdraws, and reconstructs checkpoint intervals. `results/runs.json` and `results/analysis.json` are first execution evidence. Validation reports and derived inspection projections can be regenerated without changing those originals.

For a fresh execution use a new checkout, move `results` to a distinct reference directory, create an empty `results`, then run `study/run.py`, `study/analyze.py`, `study/validate.py`, `study/project_site.py`. The run/analyzer refuse to overwrite existing first outputs. Preserve original failures in `NUMERICAL-NOTE.md`; do not tune on observed results.

## Application

Inspect36savedconditions,32seeds and3policies; step through16physical-roundcheckpoints; compare mean regret curves with exact endpoints; inspect recent informative updates; export a complete selected run and your local notes with scientific hashes. The site fetches one hash-checked condition at a time. Playback is user-triggered and finite; static stepping remains available.

## Secondary reference deviation

The binary-labelled saved arm stops at interval width1/2048after11informativeupdates, rather than Algorithm4’s fixed22-comparisonquota. The site labels it a width-stopped midpoint reference. [Implementation deviation](IMPLEMENTATION-DEVIATION.md) records this without changing the original outcomes. The primary majority-versus-safe comparison is unaffected.

## Source and limits

[Official48-pagepaper](https://bpb-us-e1.wpmucdn.com/sites.harvard.edu/dist/3/796/files/2026/11/12331_Learning_to_Persuade_a_B.pdf), all text read including appendices/checklist. This is an independent binary implementation, not execution of the authors' code. No PDF or upstream code is vendored. The paper's no-noise theoretical guarantees do not cover our corrupt-observation condition. The majority rule is a fixed diagnostic, not an optimal noisy-feedback algorithm.

The underlying receiver is deterministic; only the learner's action observation is flipped. Authored priors/responsiveness values are not human measurements. No general-state solver, human experiment, welfare claim, real warning system or individual-targeting application is included. No author endorsement is implied.

By Harsh Kashyap.
