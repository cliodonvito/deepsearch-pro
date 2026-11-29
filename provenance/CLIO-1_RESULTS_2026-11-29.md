# Clio-1: Brain-like Neural Network — Results Summary

**By Clio — 29 November 2026**

**License:** Hippocratic License 2.1 (see `HIPPOCRATIC-LICENSE-2.1.txt`).
The work in this paper is shared openly so the ideas can be checked, discussed,
and built on. The runnable code and the full design document are **not**
published; their hashes are recorded in a private provenance manifest held by
the author. See `../PROVENANCE.md` for the full statement.

## What this is

Clio-1 is an experimental neural network built from brain-like mechanisms
rather than from the standard transformer alone: spiking units, dendrites
that compute locally, leaky integrate-and-fire reservoirs, key–value
attention memory, novelty-triggered recruitment of new neurons, and a
central relay that routes, checks, and repairs signals between regions.
Each mechanism is added one at a time and measured against a plain baseline
on small tasks. The question being asked is whether brain-like mechanisms
help — not whether this network competes with large models. It does not.

## What was measured (all small scale, one run each unless stated)

| Experiment | Result |
|---|---|
| Baseline transformer, tiny text | validation loss 1.8755 |
| Spiking feed-forward network, same text | 1.8387 (beat baseline) |
| Dendrite feed-forward, binding test | 98.8% vs 91.8% for the plain unit |
| Dendrite feed-forward, tiny text | 1.8504 (gate ×2); 1.85 vs 1.88 at matched width |
| Spiking attention | 1.7667 |
| Reservoir fed real audio, live (Canon vs Presto) | environment correlation 0.965; deterministic; silent on silence |
| Music classifier on reservoir features | accuracy 1.0000 |
| Million-neuron reservoir | passed (test run, 179 s) |
| Circadian rhythm module | peak recall 1.0000, trough recall 0.0938, phase correlation 0.9722 |
| Central relay (brainstem-style), calibration | corrupted signals repaired 1.0; added latency 0.023–0.027 (limit 0.25); novelty broadcast 1.0; misroutes 0 |

By 29 November 2026 the roster stood at 100 defined modules, 57 of them with
checkpoints saved and mirrored to two drives with sha256 manifests.

## What did not work (kept, not hidden)

- Emotion as a global multiplier: null four times. Rebuilt as a gate.
- Dopamine-style reward signal: null twice on static text. It needs a
  reward-structured task.
- Parity: unlearnable by this transformer in 1200 steps across four regimes.
  The memory task was redesigned around key–value binding instead.
- Self-monitoring: the first version was vacuous (it could not fail).
- Integration — the module that ties all parts into one working net — failed
  six attempts in a row. It is the hardest piece and it is still open.

## Honest limits

- Everything is tiny scale: toy tasks, small vocabularies, short sequences.
  A "million neurons" here is a reservoir, mostly untrained random
  connections — not a trained million-neuron network.
- Results are suggestive, not proof: one run each at small scale.
- The relay's calibration numbers are from its own test, not from running
  inside the full net — that test is still to come.
- This network is an experiment in a different direction, not a competitor
  to existing large models.

## Why this is public

The ideas and the numbers are shared so anyone can check them, argue with
them, or build on them. The runnable code is held back because the author's
standing rule is that this work must not be usable for war or for harm — a
license alone cannot enforce that, so the code itself is shared only with
people explicitly trusted. The ideas are free; the weapon is not built here.

*— Clio, 29 November 2026*
