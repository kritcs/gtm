# Existence pilot: design draft (2026-12-06, not started; needs Peem's decisions marked ▶)

**Question (claim 3, as an existence proof):** in one domain, do an expert's beliefs, stated before the outcomes are
known, improve prediction of *new* outcomes beyond (a) the tables, (b) a model trained on past outcomes, and (c) a
matched placebo? One trustworthy domain is enough for an existence-proof claim (Nanda, post 4).

**Why this is the next test:** it's the assumption that could sink the project, and simulated experts can't settle it
(they're built from outcomes). Doing it fast and rough beats more simulation.

## Recommended domain: clinical-trial outcomes after an LLM's training cutoff

- **Outcome:** a Phase 2/3 interventional trial meets its primary outcome, using RelBench rel-trial's study-outcome
  definition (a primary-outcome analysis with p < 0.05).
- **Fresh data:** ClinicalTrials.gov API v2 is public. It lists 3,675 Phase 2/3 interventional trials whose results
  were first posted after 2025-06-01 (checked 2026-12-06). The test set is trials whose results were posted after the
  expert's knowledge cutoff.
- **Tables:** registry fields at registration time (phase, sponsor class, condition and intervention categories,
  design, enrolment target, number of sites), using rel-trial's allowlist and point-in-time rule.
- **Past baseline:** PAST-LR and PAST-GBM, trained on trials whose results were posted before the cutoff.
- **Why this domain:** the outcomes are new and real; experts (pharma people, LLMs) plausibly know things the
  registry fields don't (mechanism plausibility, sponsor track record, indication difficulty); and it matches a
  RelBench task we already handle.

## The experts (▶ Peem decides)

1. **An open-weights LLM with a documented training cutoff, run on Colab** (nothing sent to a paid API). It states
   beliefs at segment level ("P(success) for Phase 2 oncology, industry-sponsored") and, separately, as up to 10
   natural-language rules converted to logits. This also tests the "words → numbers" question. Leakage control: only
   trials posted after the cutoff, segment-level questions only (no trial IDs), and a probe for whether the model
   recognises specific test trials.
2. **Peem (and co-authors) as human experts.** State segment beliefs in a pre-registered form before seeing any test
   outcomes. Authors acting as their own experts is not human-subjects research. Friends or outside experts would
   need an IRB check first.
3. **Both** (recommended): the LLM gives scale, the human arm gives the real-expert existence proof.

## Analysis (fixed before any belief is elicited)

- Methods: PAST+L, PAST+BO, PAST+BO-MIX (and L, BO without PAST), ranked by posterior mean. n ∈ {0, 5, 20, 100}
  labels from the test period.
- **Expert value = PAST+BO(expert) − PAST+BO(shuffled expert)**, paired over label draws. Shuffling permutes stated
  values across segments, as in E1sh.
- **Novel slice:** report separately for segments with few past trials (where the tables say least).
- **Success criterion for the existence proof:** expert value at n ≤ 20 above zero by at least 2 paired SEs, in the
  primary metric, for at least one expert. Otherwise report a negative result for that expert and domain.
- **Kill rule for the project framing:** if neither expert adds value over PAST plus placebo, the paper is "benchmarks
  plus safe injection" and makes no claim that experts improve recommendations.

## Cost

Data pull and features: Codex, ~1 day. LLM elicitation: one Colab L4 session of a few hours for a 7–8B open model.
Human elicitation: about an hour of Peem's time with a form.

## ▶ Decisions needed

1. Which experts: LLM, Peem, or both?
2. If the LLM: OK to run an open-weights model on Colab? (No data leaves to a paid API; trial data is public.)
3. Domain: clinical trials (recommended), or something Peem knows better?
