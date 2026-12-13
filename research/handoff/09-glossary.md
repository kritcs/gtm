# 09: Glossary of internal names

These are project-internal; **none should appear in the paper** without being defined in plain words.

## Metrics and setup
- **lift@k**: hit rate among the top k ranked entities ÷ base rate. Primary metric (lift@100; lift@1% for H&M).
- **n**: number of labelled entities available to the method (0, 5, 20, 100, 500).
- **Gain / B**: method − L with a good expert. **Harm / W**: L − method with a wrong expert. **Bnet**: E1 − E1sh
  (placebo-net benefit). **W90**: 90th percentile of harm across expert draws. **Spread**: SD of harm across expert draws.
- **Pool standardisation ("pool" features)**: standardise each draw's evaluation pool with its own label-free mean/SD,
  drop zero-SD columns, clip ±10. Primary since C1x. "train" = old train-split standardisation (Bank explodes).
- **p ranking vs mean ranking**: rank by predictive probability vs by posterior mean logit. Mean is primary since C1x.
- **Label draws / expert draws**: 10 random label sets × 3 (C1, C1x) or 30 (Amendment 8) random expert corruptions.
- **ρ (reliability)**: correlation between stated and true segment logits. **ν (novelty/overlap)**: share of the
  belief outside the feature span (retired as a predictor).
- **l, l_∥, l_⊥, Ĥl**: the expert's belief vector; its part expressible by the features (= ridge projection Ĥl);
  its novel part.

## Methods (all in `fprior/inject.py`)
- **L**: labels only (Bayesian logistic regression on features H).
- **FT**: belief as a feature. **BO**: belief as an offset with a learned trust slope b ~ N(0.5, 0.5²) ("learned
  trust"). **BO-D**: per-dimension trust. **BO-H**: hierarchical trust. **BO-MIX**: evidence-weighted 50/50 mixture of
  BO and a near-zero-trust model. **BO-R**: BO on rank-Gaussianised beliefs (dropped). **BO-MMR**: minimax-regret trust
  (dropped, P11).
- **FX**: fixed offset (trust 1, not learned). **LF**: late fusion. **GE**: generalised-expectation / constraint
  injection. **KI**: kernel injection on a named relation (Tier B). **OR**: oracle prior.
- **PL**: pseudo-labels (targets expit(l), weight 1 each, registered strawman). **PL-cal**: calibrated targets
  expit(intercept + l). **PL-cal-λ**: total pseudo-label weight λ ∈ {10, 100, 1000} (per entity λ/N).
- **PAST-LR / PAST-GBM**: models trained on past outcomes (training split). **PAST+L / PAST+BO / PAST+BO-MIX**: the same
  methods with PAST-LR's logit as a fixed offset (intercept N(0, 1.5²)).
- **BO+proj**: BO-D with columns [l, Ĥl] (Amendment 8, dropped). **PROJ**: BO with Ĥl only (ablation).
- **CPR-LP**: closed-form Bayesian graph posterior centred on a calibrated founder prior. **PC-RFM**: prior-conditioned
  relational foundation model (PFN-style transformer). Versions v0, v0.1, v0.2, v0.3, v1, v2, v0g (graph), tok (tokens).

## Experts (simulated)
- **E0**: useless (ρ = 0). **E1**: reliable novel (hidden attribute, ρ = 0.9). **E1sh**: E1's values shuffled across
  segments (placebo). **E2**: reliable redundant. **E3**: novelty sweep. **E4**: wrong (ρ = −0.5). **E5**: partly right.
  **E6**: monotone-distorted. **E7**: relational (names a relation).

## Rounds and tiers
- **Tier A**: linear-Gaussian exact risk. **Tier B**: Bernoulli simulator. **C1**: learning curves (Gap claim).
  **Tier C1**: real outcomes, simulated experts. **Tier C1x**: red-teamed rerun (Amendment 7). **Amendment 8**: BO+proj.
- **P1–P14, C7.1–C7.6, A8.1–A8.6**: pre-registered predictions (see `../results/round5_preregistration.md`).
- **K1/K2**: kill criteria (`../docs/evaluation-protocol.md`). **Lockbox**: held-out datasets (rel-amazon, rel-f1).
- **Datasets**: Trial = RelBench rel-trial study-outcome; H&M = rel-hm user-churn; Bank = UCI Bank Marketing;
  Hill = Hillstrom MineThatData e-mail test; Stack = rel-stack; Avito = rel-avito.
