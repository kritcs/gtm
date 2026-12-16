# What does the founder learn from knowing the account's name?

**Proposed mechanism study, separate from the [named-account pilot](automatic-pilot.md).** The original comparison can tell us a founder's answers improve a finite list. A person who reads the very same records more skillfully can also beat every specified model and the exchanged answers. That result alone would leave the source of the advantage unknown.

## Why a second anonymous pass matters

Giving everyone the name after a first anonymous forecast confounds access to identity with extra time, reflection and practice. Randomize which accounts get a name on the second pass. Both groups get a second look. The narrow question becomes whether identity access improves forecast quality under that procedure. Brand familiarity, publicly known news, changed effort and private conversations can all contribute. This study cannot identify private knowledge alone.

## Proposed sequence

1. Use a fresh roster for this comparison so it cannot anchor the ordinary named pilot. Keep the same first trial by day 30, historical donor requirements and operational isolation. Lock the actual operator ranking and model probabilities before either round. Use all twenty eligible accounts. If outcomes or invitation delivery can be affected by who sees a name, the forecast interpretation is compromised.
2. A coordinator outside sales presents twenty randomly ordered cards containing the same dated table fields available to the automatic method, with names, addresses, distinctive text and unique identifiers removed. Use only accountable, permissioned records. Ask for one trial-start probability per card or an explicit pass. Record perceived recognition before disclosing any name. Seal the full response file independently. Retain recognized cases.
3. A separate coordinator sorts by frozen graph risk G, breaking ties by the precommitted priority. Pair adjacent accounts within each firm. After the initial lock, flip one independent fair coin per pair with a witnessed record. Hide pair membership, allocation and future cards. In shuffled order show the same facts plus the true account name for one and a neutral code for the other. Never show an incorrect name. Use the same time allowance, prompts and no lookups. Record both response times, passes and any information leak. Seal before the earliest invitation.
4. Keep forecasts and assignments away from the operating team. Do not let the forecaster change invitations or follow-up. Track all twenty accounts, including passes. If a name lets the founder infer another identity, interference is possible. Report this as a design limitation. If the founder controls the outreach, use already scheduled automatic operations with independent staff or postpone.
5. Retain verified starts, verified nonstarts and unknowns. Reconcile tracking through day 37 as in the pilot. Track every account for this contrast. A shortlist-only check can miss decisive records. No local label update during either round.

## Analysis to register before use

Let improvement be initial squared probability error minus second-round error, with G replacing each explicit pass. Subtract the anonymous retest improvement from the revealed account's improvement in each pair. Average ten contrasts per firm, then average firms equally. Include all assigned cards. A positive mean favors identity access. Bound each unknown using its single shared binary outcome across both forecasts. Report both endpoints, pass and recognition rates, and per-firm results. Distinguish failure to establish a gain from evidence that it is absent. For a future directional gate require the lower bound above zero, count a nonpositive upper endpoint against it, otherwise leave it unresolved. This finite-sample gate alone cannot establish generalization.

[Offline arithmetic](../scripts/identity_bounds.py) provides exact fractions and a two-sided paired randomization test for one fully resolved firm only. It enumerates all 1,024 assignments under the sharp null that no account's improvement changes with the assignment. It assumes independent fair coins, fixed pairs, and no cross-account effects for the account-level interpretation. No p-value is returned on missing outcomes or for pooled firms. Five firms are a rehearsal. This utility cannot authenticate assignment or timing.

Input to `score(rows)` is one dictionary per account. Fields are strings. Use S, A and P followed by digits for startup, account and pair. Each pair has one reveal and one retest. The stored automatic probability and two forecasts use decimals in [0,1]. Only the forecasts can be 'pass'. Use '0', '1' or '?' for event. [Unit tests](../tests/test_identity_bounds.py) provide executable fictional examples.

```python
import csv
from scripts.identity_bounds import score

with open("runs/identity/locked.csv", newline="") as source:
    print(score(csv.DictReader(source)))
# header: startup,account,pair,arm,g,p0,p1,event
```

## Interpretation

| Named pilot | Identity comparison | What to investigate |
|---|---|---|
| Better list | Positive | Test whether a dated, permissioned private fact adds value once both arms see the same public facts and name. |
| Better list | Unresolved or negative | Same-record expertise, recognition despite masking and limited power can explain this. Try a stronger table learner before making an information claim. |
| No list gain | Positive | Locate whether useful revisions occur away from the top-five threshold. Preserve the failed list result. |
| No list gain | No reliable identity gain | Stop scaling a learned trust model on this evidence. Document coverage and uncertainty. |

A stronger later contrast would randomize disclosure of one independently timestamped private fact to outside forecasters who all see the same name and public facts. That would test the value of a transferable fact. It would still leave tacit founder skill open. No partner data, assignments or contacts have been collected here.
