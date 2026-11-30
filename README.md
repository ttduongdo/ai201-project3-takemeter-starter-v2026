# TakeMeter

> ### 👋 Start here
>
> **New to this repo? Read [RUNNING.md](RUNNING.md) first** — setup, the
> notebook, the baseline, and what to do when something breaks.
>
> Once `python test.py` passes:
>
> ```bash
> head -5 data/practice_labels.csv     # the shape your labels.csv needs
> ```
>
> Then open `takemeter.ipynb` **in this folder** — in VS Code, or with
> `jupyter notebook` if you prefer. Pick the kernel: the `.venv` inside this
> project. Run section 1, which reports the hardware you'll be training on.
> Everything else waits until you have data.
>
> Nothing to upload, nothing to connect, no accounts and no keys. The notebook
> runs on your machine and writes next to your code.
>
> **The rest of this file is your submission.** Fill it in as you go.

---

<!-- ─────────────────────────────────────────────────────────────────────────
     HOW TO USE THIS FILE

     Unit 5 asks for the first five sections. Unit 6 adds the five below them.

     Everything is pasted as TEXT. No screenshots, no images.

     ⚠️ The confusion matrix especially. The notebook prints one as a markdown
     table, ready to copy. A screenshot of a matrix earns nothing. Paste the
     table.
     ───────────────────────────────────────────────────────────────────────── -->

<!-- ═══════════════════════ UNIT 5 — THE BUILD ═══════════════════════ -->

## What This Does

<!-- Your community, and what your classifier sorts posts into. Three or four
     sentences. -->
Sorts text posts from r/airplanechefs (a subreddit for the mobile game Airplane Chefs) by 4 categories: 
- sharing something others can use, 
- complaints about the game, 
- celebrating progress,
- asking for help. 



---

## Label Taxonomy

<!-- Each label: a one-sentence definition and two real examples from your
     reading. Then your decision rule for the hardest boundary.

     The decision rule is worth a point on its own and it's the thing most
     people leave out. Every taxonomy has a hardest boundary. Name yours. -->

### `tip`

**Definition:** Shares specific and helpful information about the game that other players can use, such as level costs and priority upgrades.

**Example 1:**
> Hit and trial findings for daily challenge - Serve 100 Bowls of Beans in London — Did a first Serve 100 daily challenge today and thought this might help someone. You end up serving these many bowls on the following levels - 46 - 10, 47 - 12, 48 - 19, 49 - 13, 50 - 9. Obviously Lvl 48 is the best so far.

**Example 2:**
> Serve 100 Creme Brulees in Paris — Just thought to share. I did level 49 twice so i can confirm if it's really 19

### `complaint`

**Definition:** Complains about the game/game developers/ads/price/difficulty.

**Example 1:**
> I wish the game wasn't so money dependent — it seems like to do good in this game u gotta spend money on everything, from needing gems to upgrade and needing fuel because it takes so long to replenish. and this isn't really a problem for me but I think it's unfair for ppl who enjoy the game but don't necessarily have that ability to spend a lot of money

**Example 2:**
> Does anybody else feel that the daily tasks are getting worse day by day? — Why would I play 7 levels just to get coins?


### `milestone`

**Definition:** Annouces personal achievement on the game.

**Example 1:**
> finished every airport — i've 3-starred every airport, now I don't know what to do with my life. lmao just kidding. but i really hope they make a new airport soon. [...] i'm proud i finished this game without buying anything

**Example 2:**
> All airports done ✅ What to do now? — I'm done with all the airports. I don't know what to do with my life now 🥲

### `question`

**Definition:** Needs an answer from other players to proceed, such as why something is broken or how to do something.

**Example 1:**
> Why isn't my bacon fryer working? — I can do a first round but not a second it's so annoying and I don't have enough gems to upgrade it was fine before upgrading is this a glitch?

**Example 2:**
> What's wrong with the game today? — Everytime i select an airport my game crashes. Does anyone experience this at the moment?

### The hardest boundary

**Which two labels:** `complaint` vs. `question`, since complaints are often phrased as questions ("?")

**The decision rule I used every time:** 
- If the post would still make sense without the question then it's `complaint`. 
- If it needs a reply to be complete, it's `question`. 
- Example: "Do they really think we have money like that??! - What's up with these prices on airplane chefs?? I dont mind spending $5 bucks [...] but this is ridiculous!" These are framed as questions but OP doesn't actually need an answer. "Why isn't my bacon fryer working?" can't be resolved without an answer, so it's a `question`.
<!-- e.g. "If the post names a specific checkable fact, it's `analysis`, even
     if the tone is heated." -->



---

## The Dataset

<!-- Where you collected from, how you labelled, your counts, and three hard
     cases. -->

**Where the posts came from:** r/airplanechefs, a public subreddit for the mobile cooking game Airplane Chefs. I downloaded Reddit's public JSON listing for the sub (300 posts) and kept the only text posts which trims the total down to 212.

**How I labelled them:** I labelled 22 posts cold first and pre-labelled the other 190 with Claude, given my definitions and boundary rules. I then review all the pre-labelled posts and have the AI flag hard cases to tighten the rules.
<!-- Cold first? Pre-labelled with AI and corrected?
Say so plainly — the disclosure is required, not penalised. -->

**Counts per label:**

| Label | Count | Share |
|---|---|---|
| `complaint` | 69 | 32.5% |
| `question` | 63 | 29.7% |
| `tip` | 58 | 27.4% |
| `milestone` | 22 | 10.4% |
| **Total** | 212 | 100% |

**Three hard cases**

<!-- Any post that made you pause: what it was, which two labels it could have
     been, and what you chose. These are worth more than the easy 190. -->

**1.**
> *The post:* "I really enjoy this game but…" — "I enjoy playing this game a lot.. when I bought Los Angeles map I liked it at first but then it became too much to do for a while so I stopped playing and moved on to another world.. does anyone else feel like this or is is just only me"
>
> *Could have been:* `question` or `complaint`
>
> *I chose `complaint`, because:* it ends with a question mark, but "does anyone else feel like this" only invites agreement. The post makes its point with the question removed, so it's a `complaint`.

**2.**
> *The post:* "We need to report them to the App Store!!" — "Everyone that isn't getting rewards after watching ads should report them on the App Store. Nordcurrent obviously doesn't care but the App Store might. Go to the App Store app look up airplane chef, scroll down and press report a problem."
>
> *Could have been:* `tip` or `complaint`
>
> *I chose `tip`, because:* it gives concrete steps another player can follow, even though it's driven by a complaint about the ads.

**3.**
> *The post:* "Finally reached 150 smiles on a level!" — "Location: Singapore (Level 50) I have the first class seats here btw, though they aren't fully upgraded"
>
> *Could have been:* `milestone` or `tip`
>
> *I chose `tip`, because:* the title is an achievement, but the level and the seat upgrades are details another player could use to repeat it.

---

## The Training Run

<!-- Your starting model, your settings, and anything you changed and why. -->

**Base model:** `distilbert-base-uncased`

**Settings:** 3 epochs, learning rate 2e-5, batch size 16, seed 42, max length 128 tokens<!-- epochs, learning rate, batch size, seed -->

**Anything I changed from the defaults, and why:** None

**Split sizes:** train 148, val 32, test 32 (70/15/15). `milestone` has only 3 examples in the test split.
<!-- train / val / test, and per-label counts in the test
split. If a label had fewer than about 8 in test, say so — it explains a lot
of next unit's variance. -->

| Label | Train | Val | Test |
|---|---|---|---|
| `tip` | 40 | 9 | 9 |
| `complaint` | 48 | 11 | 10 |
| `milestone` | 16 | 3 | 3 |
| `question` | 44 | 9 | 10 |


---

## How I Used AI

<!-- Two specific moments — what you asked, what came back, what you changed.

     ⚠️ Plus disclosure of any pre-labelling. If you had a model pre-label a
     batch and then read and corrected every one, say that. It's an allowed
     workflow and disclosing it costs you nothing. Not disclosing it is the
     problem. -->

**Moment 1: acceptance criteria**

- *What I asked for:* Help with choosing criteria 4 and 5.
- *What came back:* A draft with numbers and reasons for each. Criterion 4 was a self-consistency check (re-label 30 posts a week later), and criterion 5 was a test of whether the model's high-confidence predictions are right more often.
- *What I changed:* I thought both were too complicated for 200 posts so I replaced them. Criterion 4 became "beats the always-guess-the-biggest-label baseline by 15 points", and criterion 5 became a cap on `question` vs. `complaint` confusion (hardest boundary).

**Moment 2: checking my cold labels**

- *What I asked for:* I sent my 22 cold-labelled rows and asked Claude to pre-label the rest with my existing definitions and rules.
- *What came back:* 190 rows labelled and marked with "ai-label".
- *What I changed:* I reviewed the pre-labelled rows and corrected its decision on about 15 posts + tightened the rules.


**Pre-labelling disclosure:** I also asked Claude to flag posts that genuinely don't fall into any of the 4 labels as "hard case". They were either official game announcements, jokes, discussion prompts, or can fit 2 labels equally. I'm not sure if I should drop these from the dataset or allow for some weaker labelling.

<!-- ═══════════════════════ UNIT 6 — THE TEST ═══════════════════════

     Don't fill these in during unit 5.
     ═══════════════════════════════════════════════════════════════════ -->

---

## Baseline vs. Trained

<!-- Both models on the same posts. `python baseline.py --trained results.json`
     prints this table for you. -->

| Measure | Baseline | Trained | Difference |
|---|---|---|---|
| Overall accuracy | 0.531 | 0.469 | -0.062 |
| Macro F1 | 0.333 | 0.311 | -0.022 |
| F1 — `complaint` | 0.000 | 0.645 | +0.645 |
| F1 — `milestone` | 0.000 | 0.000 | +0.000 |
| F1 — `question` | 0.667 | 0.400 | -0.267 |
| F1 — `tip` | 0.667 | 0.200 | -0.467 |

**What I predicted before I looked:** 148 posts in the training set are not enough to improve overall accuracy substantially, but I expect it to hit 0.6. F1 for `complaint` would probably improve the most out of the 4 labels since it has the most posts.
<!-- Milestone 1 asks you to write this BEFORE seeing the trained numbers. A
     prediction made afterwards isn't one. -->

**What the gap actually means:** The baseline built from my definitions beat my trained model by 2 posts (0.531 vs. 0.469 accuracy). Training helped only on `complaint` (F1 0.645 vs. 0.000) and hurt on `tip` (F1 0.200 vs. 0.667) and `question` (F1 0.400 vs. 0.667), and both scored 0.000 on `milestone` (3 test posts). A no-definitions run scored the highest of the three at 0.594, so a general model with no training did at least as well as mine every time. In plain terms, fine-tuning on 148 posts did not beat a general model, and the only label where it clearly won was the largest one. I'm not sure yet whether the cause is undertraining or too few posts or noisy labels.
<!-- If the baseline matched your trained model, your fine-tuning added
     nothing — and that is a real finding, not a failure. Say it plainly. -->



---

## Run Log — Before

<!-- Five criteria across three seeds. The notebook's section 6 prints the
     spread table; the Target and Verdict columns are yours. -->

| Criterion | Target | Seed 42 | Seed 7 | Seed 2024 | Verdict |
|---|---|---|---|---|---|
| 1. Overall accuracy | ≥ 0.65 | 0.469 | 0.406 | 0.375 | **MISSED** |
| 2. Every label F1 | ≥ 0.60 on all 4 labels | 1 of 4 | 0 of 4 | 0 of 4 | **MISSED** |
| 3. Balance | no label >50% or <10% | 32.5% max, 10.4% min | same | same | **MET** |
| 4. Beats largest-label share | by ≥ 15 points | +15.6 pts | +9.4 pts | +6.3 pts | **MISSED** |
| 5. Boundary errors | `question`↔`complaint` ≤ 25% each way | `question`→`complaint` 60% | `question`→`complaint` 100% | `complaint`→`question` 60% | **MISSED** |
### Confusion matrix

<!-- ⚠️ TYPED AS A MARKDOWN TABLE. The notebook prints one ready to paste.
     An image of a matrix earns nothing. -->

| true \ predicted | tip | complaint | milestone | question |
|---|---|---|---|---|
| **tip** | 1 | 3 | 0 | 5 |
| **complaint** | 0 | 10 | 0 | 0 |
| **milestone** | 0 | 2 | 0 | 1 |
| **question** | 0 | 6 | 0 | 4 |

**My biggest off-diagonal number, and what it means:**
6 real `question` posts were called `complaint`, and 0 real `complaint` posts were called `question`, so the model hasn't learned where `complaint` ends and `question` begins, and it leans in one direction only.
<!-- Not "the model made mistakes" — WHICH boundary it didn't learn, and which
     direction. "7 real analysis posts were called hot_take and only 3 went the
     other way" is a direction, not just an error rate. -->



---

## Verdicts and Diagnoses

<!-- MET or MISSED against LAST UNIT's target. The target has to hold across
     all three seeds, not turn up sometimes. -->

| # | Criterion | Target | Verdict | How I decided |
|---|---|---|---|---|
| 1 | Overall accuracy | ≥ 0.65 | **MISSED** | 0.469, 0.406 and 0.375 across 3 seeds|
| 2 | Every label F1 | ≥ 0.60 on all four | **MISSED** | Only `complaint` cleared 0.60 on seed 42 |
| 3 | Balance | no label >50% or <10% | **MET** | 32.5% max, 10.4% min |
| 4 | Beats largest-label share | by ≥ 15 points | **MISSED** | Only seed 42 beats it by 15.6 pts |
| 5 | Boundary errors | ≤ 25% each way, `question`↔`complaint` | **MISSED** | Seed 42: `question`→`complaint` 60%`; Seed 7: `question`→`complaint` 100%. Seed 2024: `complaint`→`question` 60% |

**Diagnoses**
- **C2: Too few `milestone` examples:** I have only  16 `milestone` posts in training and 3 in test, and the model never predicted the label, so it probably was not enough for the model to learn.
- **C2: Long `tip` posts might be cut off:** the model reads only the first 128 tokens and `tip` posts are the longest, so the numbers might not make the cut off. Needs testing.
- **C5: Hard label pair `complaint` vs. `question`:** The error direction flipped between seeds which looks like the model collapsing onto one label.
- **C1, C4: Not enough training data in general:** on seeds 42 and 7 the model called 21 and 29 of 32 test posts `complaint`, never predicted `milestone`, and rarely predicted `tip`, which fits a task the model can't reach from 148 training posts.

<!-- For each miss: the cause, and how you know. The four common causes are:
     too few examples for a label, a boundary you applied inconsistently, a
     genuinely hard label pair, and a task the model can't reach from this
     much data.

     ⚠️ Use your agreement report as evidence. It is the only instrument you
     have that can tell a LABELLING problem from a MODEL problem, and this
     section is graded on whether you used it that way. -->



---

## Agreement Report

<!-- Your rate against the staff set, and every disagreement adjudicated.

     Remember you labelled these 30 under the STAFF taxonomy in
     data/staff_taxonomy.md, not your own — so every argument below is made
     from those definitions and those decision rules. -->

**Agreement rate:** 30 / 30 = 100%

<!-- Nobody grades this number. A 60% who argues every disagreement from the
     stated rules beats a 95% who wrote "staff was right" nine times. Several
     of the 30 were chosen because they're genuinely ambiguous — you should be
     winning some of these. -->

**Disagreements** None

<!-- Three lines each: the post, both labels, and who you think is right and
     why — grounded in the staff definitions you were both applying.

     Then sort each into one of three piles:
       (a) the rule covered it and I applied it loosely → a consistency problem
       (b) the rule genuinely doesn't say               → a gap in the definitions
       (c) the rule is ambiguous here and my reading is defensible → argue it.
           This is a legitimate win.

     Pile (a) is the one that matters most for your diagnosis: if you applied a
     written rule two different ways on 30 posts, that is direct evidence about
     what you did across your own 200. -->

**1.**
> *The post:*
>
> *Staff said / I said:*
>
> *My call, and why:*
>
> *Which pile:*

**2.**
> *The post:*
>
> *Staff said / I said:*
>
> *My call, and why:*
>
> *Which pile:*

**What the pattern in my disagreements tells me:**



---

## The Improvement

**What I changed:** 3 epochs to 8 epochs

**Which diagnosis pointed at it:** My first diagnosis actually pointed at not enough data: `milestone` had an F1 of 0 on all three seeds, with only 3 test posts. I added 21 `milestone` posts to training only. Accuracy did not move meaningfully, which makes sense because `milestone` is only 3 of 32 test posts, so even a perfect score on it could only add about 9 points. The confusion matrices showed the model collapsing onto `complaint`, and with 148 training posts at batch size 16, 3 epochs is only about 30 update steps. I concluded the model was undertrained, so I raised the epochs.

### Run Log — After

| Criterion | Target | Seed 42 | Seed 7 | Seed 2024 | Verdict |
|---|---|---|---|---|---|
| 1. Accuracy | ≥ 0.65 | 0.656 | 0.625 | 0.656 | **MISSED** (2 of 3 seeds) |
| 2. Every label F1 | ≥ 0.60 | min 0.000 (`milestone`) | min 0.000 (`milestone`) | min 0.500 (`milestone`) | **MISSED** (`milestone` fails on all 3 seeds; `question` 0.556 and `complaint` 0.560 / 0.571 on some) |
| 3. Label balance | no label > 50% or < 10% | 32.5% max / 10.4% min | same | same | **MET** |
| 4. Beats largest-label share | accuracy ≥ 32.5% + 15 pts = 0.475 | +33.1 pts | +30.0 pts | +33.1 pts | **MET** |
| 5. Confusion direction | ≤ 25% `question`→`complaint` and ≤ 25% `complaint`→`question` | 30% / 0% | 20% / 20% | 20% / 40% | **MISSED** (1 of 3 seeds) |


**Did it help, and how do I know:** Yes, it helped substantially but did not meet every criterion. 
- Mean accuracy rose 0.417 → 0.646 and macro F1 0.263 → 0.546. 
- C4: went from failing to passing on all 3 seeds.
- C1: went from failing on all 3 seeds to passing on 2. 
- C2: `tip` and `question` F1 improved on every seed. Still fails because `milestone` is still barely predicted, and it has only 3 test posts, so one post moves its F1 by a lot.
- C5: improved on seed 7 but not overall

<!-- If it didn't, say so. Relabelling that didn't help is a genuinely
     interesting result and earns full credit. -->



---

## What's Still Broken

<!-- For each criterion still missed: what you'd do, and why you stopped. -->
**C1 (accuracy ≥ 0.65), missed on seed 7 (0.625).** I would run more epochs or a faster learning rate together, since 8 epochs at 5e-5 reached 0.688 to 0.750 on all 3 seeds.

**C2 (every label F1 ≥ 0.60) missed on all 3 seeds, mainly by `milestone`.** I would collect more real `milestone` posts and enlarge the test set to at least 8 `milestone` posts. I stopped because Reddit blocked my scraping, and adding 21 real and 20 synthetic posts did not change accuracy.

**C5 (≤ 25% each way between `question` - `complaint`), missed on seed 42 (30% `question`→`complaint`) and seed 2024 (40% `complaint`→`question`).** I would re-read the confused posts and check whether I applied the complaint-versus-question rule the same way each time.


**The gap between what I meant my labels to capture and what the model learned:** I meant `milestone` to mean "I achieved something, with nothing a reader can act on", but the model sent most of those test posts to `complaint` or `question`, so it hasn't learned that distinction (F1 0.000 / 0.000 / 0.500). The `question` and `complaint` boundary is still unstable: it leans toward `complaint` on seed 42 and toward `question` on seed 2024, which suggests the boundary itself is ambiguous in my data.
<!-- Two sentences. Your confusion matrix is the evidence. -->



<!-- ═════════════════════════════════════════════════════════════════════

     SUBMISSION CHECKLIST — unit 5

       [ ] criteria.md has five numbered criteria, each naming a NUMBER
       [ ] Each has a reason underneath tied to your data or taxonomy
       [ ] labels.csv: at least 150 rows, text/label/note, ONE file not split
       [ ] No label above 70%
       [ ] All five unit 5 sections have real content
       [ ] Label Taxonomy includes the decision rule for your hardest boundary
       [ ] The Dataset includes three hard cases
       [ ] results.json and test_split.csv committed (the notebook does this)
       [ ] At least four new commits
       [ ] Repository URL submitted — WRITE IT DOWN

     SUBMISSION CHECKLIST — unit 6

       [ ] Baseline vs. Trained table, with your prediction written beforehand
       [ ] Run Log — Before, five criteria across three seeds
       [ ] Confusion matrix TYPED AS A MARKDOWN TABLE
       [ ] A verdict on every criterion
       [ ] A diagnosis for every miss, using the agreement report as evidence
       [ ] Agreement Report with every disagreement adjudicated
       [ ] One improvement, with Run Log — After
       [ ] What's Still Broken
       [ ] results_three_seeds_before.json, results_three_seeds_after.json,
           baseline_results.json and
           agreement_results.json committed
       [ ] At least four new commits
       [ ] The SAME repository URL as last unit

     Do not delete and recreate this repository.
     ═════════════════════════════════════════════════════════════════════ -->

---

## Capstone

**What This Extends**
TakeMeter (the r/airplanechefs classifier), now able to return its top two labels with probabilities for any post, not just one label.

**The Shape**
Shape C: Given a post, the classifier returns its two most likely labels and their probabilities, for example `question 0.52, complaint 0.41`, so a post on the question/complaint boundary shows both readings. My evidence is how often the true label is among the two returned.
Out of scope: Not retraining/changing the model, adding labels or data, and not building a new interface. It runs as a command-line script with a log file.

**The Build**
Run the extension script [top2.py](top2.py):

```bash
python top2.py evaluate                   # train the 3 seeds, measure how often the true label is in the top 2
python top2.py predict "post text"        # top 2 labels + probabilities
```

### Example output:

```
question 0.53, complaint 0.31  | "Why isn't my bacon fryer working? I can't do a second round, is this a glitch?"
```

- **What's new:** a softmax over the model's 4 scores, keeping the best two. `evaluate` reports top-1 and top-2 accuracy per seed and per label, how many top-1 misses the second label rescues, and lists every post where the true label is not in the top two. Trained models are cached in `models/seed_<n>/` (gitignored) so `predict` doesn't retrain but reuses seed 42.
- **Output files:** [top2_log.txt](top2_log.txt) and [top2_results.json](top2_results.json).

### First results (true label among the 2 returned):

| Seed | Top-1 | Top-2 | Top-1 misses rescued by 2nd label |
|---|---|---|---|
| 42 | 0.656 | 0.812 | 5 of 11 |
| 7 | 0.625 | 0.844 | 7 of 12 |
| 2024 | 0.656 | 0.875 | 7 of 11 |
| Mean | 0.646 | 0.844 | |

Top-2 catches `complaint` on all 10 test posts on every seed and `question` on 9 or 10, but `milestone` stays at 0.00, 0.00 and 0.33, the same as top-1. The returned pair helps on the `question`/`complaint` boundary but does nothing for the label the model couldn't learn.

**Original system still works (regression check):** top-1 accuracy from the new script (0.656 / 0.625 / 0.656) matches my "Run Log — After" for the 8-epoch run exactly, so reading out the top two didn't change the model's top prediction.

**Instrumentation**
Every `predict` call appends one JSON record per post to [top2_runs.jsonl](top2_runs.jsonl). Fields:

| Field | What it holds |
|---|---|
| `timestamp` | when the post was scored (ISO, local time) |
| `input` | the post text that came in |
| `status` / `error` | `ok`, or `error` with the exception type and message |
| `top2` | the two labels and their probabilities (`null` on error) |
| `duration_ms` | time to score that one post |
| `model_load_ms` | time to load the model for this command (same on every record from one command) |
| `model` | which saved model was used |
| `true_label`, `in_top2` | only when the input is a CSV with a `label` column: the real label, and whether it is in `top2` |

Failures are logged too: a blank or empty post is rejected with a `ValueError`, and a missing model writes an error record before exiting.

#### Sample run

```
python top2.py predict --csv test_split.csv --limit 10
```


```json
{
  "timestamp": "2026-11-30T06:05:32.279",
  "input": "Do you have any strategy? — Hey guys! I was wondering if there’s a str…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "complaint", "prob": 0.4388}, {"label": "question", "prob": 0.2734}],
  "duration_ms": 1335.7,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "question",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.299",
  "input": "Which location is the most 'upgrade' heavy? — Mumbai has been a nightm…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "question", "prob": 0.532}, {"label": "complaint", "prob": 0.2963}],
  "duration_ms": 19.2,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "question",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.320",
  "input": "New York: Serve 100 Clam Chowder — Got this task today and thought to …",
  "status": "ok",
  "error": null,
  "top2": [{"label": "complaint", "prob": 0.3327}, {"label": "question", "prob": 0.3035}],
  "duration_ms": 20.9,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "tip",
  "in_top2": false
}
{
  "timestamp": "2026-11-30T06:05:32.346",
  "input": "Hit and trial findings for daily challenge - Serve 100 Bowls of Beans …",
  "status": "ok",
  "error": null,
  "top2": [{"label": "tip", "prob": 0.5731}, {"label": "question", "prob": 0.2026}],
  "duration_ms": 25.1,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "tip",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.367",
  "input": "Annoying uncloseable ads — Anyone else getting those “Township” ads wh…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "complaint", "prob": 0.4459}, {"label": "question", "prob": 0.3653}],
  "duration_ms": 20.6,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "complaint",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.395",
  "input": "Anybody else feel like the ads have become annoyingly long lately? — L…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "complaint", "prob": 0.5099}, {"label": "question", "prob": 0.3472}],
  "duration_ms": 28.0,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "complaint",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.422",
  "input": "how to complete this task? — https://preview.redd.it/9pat4z1bicld1.png…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "tip", "prob": 0.3485}, {"label": "question", "prob": 0.3355}],
  "duration_ms": 27.5,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "question",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.443",
  "input": "95 smiles task Manila — I was able to complete this task at level 40 a…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "tip", "prob": 0.5946}, {"label": "question", "prob": 0.1669}],
  "duration_ms": 20.0,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "tip",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.469",
  "input": "Mexico City chefs challenge — need advice: I’m fairly new to this game…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "tip", "prob": 0.3339}, {"label": "question", "prob": 0.3283}],
  "duration_ms": 26.2,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "question",
  "in_top2": true
}
{
  "timestamp": "2026-11-30T06:05:32.489",
  "input": "Shanghai: Pass a level without serving any mooncakes — I had success w…",
  "status": "ok",
  "error": null,
  "top2": [{"label": "tip", "prob": 0.488}, {"label": "question", "prob": 0.2121}],
  "duration_ms": 19.7,
  "model_load_ms": 73.0,
  "model": "models/seed_42",
  "true_label": "tip",
  "in_top2": true
}
```

One failed run, from `python top2.py predict ""`:

```json
{
  "timestamp": "2026-11-30T06:05:36.805",
  "input": "",
  "status": "error",
  "error": "ValueError: empty input rejected",
  "top2": null,
  "duration_ms": 0.0,
  "model_load_ms": 53.7,
  "model": "models/seed_42"
}
```

The first post takes 1336 ms (one-time warmup); the next 9 take 19–28 ms. The true label is in the top 2 for 9 of these 10 posts. 
The one miss is the `tip` post "New York: Serve 100 Clam Chowder", scored `complaint 0.33, question 0.30`.


**What It Costs**

Measured by running `python top2.py predict --csv test_split.csv --limit 10` x 10 times (100 posts), timing each command and reading per-post times from the log.

| Measure | Result over 10 commands |
|---|---|
| Whole command, wall clock | mean 4.87 s (one cold run 8.64 s) |
| Model load | mean 60 ms |
| First post in a command | mean 150 ms |
| Each later post | mean 23.6 ms (17.6–53.3 ms) |
| 100 people a day, one command each | 100 × 4.87 s = 487 s, about 8 minutes |
| 100 posts in one command | about 4 s startup + 0.15 s + 99 × 0.0236 s ≈ 6.5 s |


---



📖 **How to run this project: [RUNNING.md](RUNNING.md)**
