# Step 4: Household segments with k-prototypes

Every number here was computed from `data/hh_free_cash.csv` plus four raw HCES 2023-24 files (all 2,61,953 households, survey-weighted) by the scripts named below. Nothing was estimated by hand. As decided in Step 2, the **broad** essentials list is the central case and the **main** list is the sensitivity.

## Result in four lines
- India's 29.17 crore households fall into **six segments**. They range from "small, older, mostly offline" households (3.3 crore, median broad free cash ₹613 a month) to "light essentials, big purchases" households (3.4 crore, median ₹4,453).
- **Segments separate free cash about twice as well as spending level alone.** Six segments explain 15.2% of the differences in households' free cash; six equal-sized spending groups explain 6.7%. On a log scale it's 20.2% vs 6.2%. This answers Step 3's point that spending alone is a weak screen.
- **Four of the six segments have almost the same essentials load (90-92% of the budget).** What separates them is how well off they are, where they live, how they earn and whether they are online. Only one segment (S6) has a clearly lighter load (78%), and for 59% of its households that's because they bought a big durable item that year.
- **The segments are stable.** If we re-draw the survey's villages and urban blocks and redo the whole thing, households land in the same segment again (agreement score 0.92 out of 1 on average, 0.81 in the worst of 10 re-draws).

## The six segments
Numbered from lowest to highest median broad free cash. "cr" = crore households. Free cash is per household per month.

| | Segment | Households | Rural | Median MPCE | Median size | Essentials share (broad) | Free cash p10 / median / p90 (broad) | Median free cash (main) | Anyone online | Online purchase or payment | Two-wheeler |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Small, older, mostly offline | 3.26 cr (11.2%) | 76% | ₹4,797 | 2 | 92.5% | ₹70 / ₹613 / ₹1,693 | ₹2,297 | 17% | 8% | 17% |
| S2 | Young urban singles | 1.83 cr (6.3%) | 20% | ₹12,989 | 1 | 92.4% | ₹174 / ₹1,280 / ₹4,190 | ₹4,926 | 99.5% | 70% | 38% |
| S3 | Rural labour families | 6.08 cr (20.9%) | 88% | ₹2,980 | 5 | 91.4% | ₹452 / ₹1,287 / ₹2,732 | ₹4,699 | 69% | 20% | 40% |
| S4 | Rural farm and business families | 8.02 cr (27.5%) | 84% | ₹3,703 | 5 | 90.6% | ₹677 / ₹1,765 / ₹3,739 | ₹6,834 | 100% | 47% | 77% |
| S5 | Urban salaried families | 6.56 cr (22.5%) | 31% | ₹6,981 | 4 | 91.4% | ₹778 / ₹2,164 / ₹5,040 | ₹9,016 | 100% | 75% | 81% |
| S6 | Light essentials, big purchases | 3.43 cr (11.7%) | 72% | ₹5,487 | 4 | 78.2% | ₹2,391 / ₹4,453 / ₹10,116 | ₹9,701 | 93% | 56% | 79% |
| | **All India** | 29.17 cr | 66% | ₹4,153 | 4 | 90.4% | ₹468 / ₹1,713 / ₹4,708 | ₹6,384 | 83% | 46% | 61% |

What else stands out (full table: `outputs/step4_segment_profiles.csv`):
- **S1** households have a median head age of 60. 38% have a woman as head, and 39% report no member in paid work in the last year. They have the least room for any EMI: only 29% have ₹1,000 of broad free cash.
- **S2** heads have a median age of 30. 61% rent their home and 36% of heads are graduates. 42% report no member doing economic activity in the last year; the survey doesn't say why (it could be students or people living on money from family), so we don't guess.
- **S3** is the poorest segment by spending per person. Nearly half (48%) of these households live mainly on casual labour, and they are concentrated in Uttar Pradesh (22%), Bihar (16%) and West Bengal (12%).
- **S4** is the biggest segment: farming and small business families in villages. Every household in it has someone online, and 77% own a two-wheeler.
- **S5** has the most formal jobs (47% salaried) and the highest share of online purchases (75%).
- **S6** is defined mainly by its light essentials load. 59% of its households bought durables worth more than 10% of their monthly budget that year, against 13% nationally, and durables make up 67% of its free cash. So a good part of its "room" is money already spent on a phone, bike or appliance. That's exactly the purchase a small-ticket loan would finance, but it isn't proof of spare monthly income.

**EMI preview** (share of households whose broad free cash is at least ₹X; **not the market size**, Step 5 decides what share of free cash can safely go to an EMI):

| | ₹500 | ₹1,000 | ₹2,000 | ₹3,000 | ₹5,000 |
|---|---|---|---|---|---|
| S1 Small, older, mostly offline | 58% | 29% | 6% | 1% | 0% |
| S2 Young urban singles | 76% | 58% | 34% | 20% | 7% |
| S3 Rural labour families | 88% | 64% | 24% | 7% | 1% |
| S4 Rural farm and business families | 95% | 79% | 42% | 19% | 4% |
| S5 Urban salaried families | 96% | 84% | 54% | 32% | 10% |
| S6 Light essentials, big purchases | 100% | 100% | 95% | 79% | 41% |
| All India | 89% | 72% | 43% | 25% | 9% |

The main-list version of this table is in `outputs/step4_emi_preview_by_segment.csv`.

## What k-prototypes is
Clustering means sorting households into groups so that households in the same group are alike and the groups are different from each other. Nobody tells the method what the groups should be; it finds them.

- **k-means** is the classic method, but it only works with numbers (spending, household size).
- **k-modes** works only with categories (rural/urban, livelihood).
- **k-prototypes** (Huang, 1997/1998) combines the two. It measures how far a household is from a segment's "centre" in two parts:
  - for the number columns, the usual squared distance (after putting every column on the same scale);
  - for the category columns, **gamma × the number of categories that don't match** the centre's.

  The centre of each segment is the (weighted) average of its numbers and the most common value of each category.

It works in a loop: (1) pick k starting centres; (2) put every household in its nearest segment; (3) recompute each centre; (4) repeat until no household changes segment. Because the result depends on the starting centres, we try 10 starts and keep the best one (the one with the lowest total distance, the "cost").

**Gamma** sets how much a category mismatch counts against a difference in the numbers. We use Huang's rule of thumb: half the average spread of the number columns. Since we standardise them, that's 0.5. We also tested 0.25 and 1.0 (below).

## What we used to segment, and why
| Type | Column | Why |
|---|---|---|
| Number | log of MPCE (spending per person) | How well off the household is (Step 1) |
| Number | broad essentials share of budget | The "load" that Step 3 showed varies widely at the same spending level |
| Number | log of household size | An EMI is paid per household; size changes how much is left |
| Number | share of members (aged 3+) who used the internet in the last 30 days | Digital reach, which Step 5's SAM needs |
| Category | rural / urban | Different prices, jobs and lenders |
| Category | livelihood: self-employed farming, self-employed non-farm, regular salary, casual labour, no earning activity | Income stability is what lenders care about after income level |
| Category | owns a motorcycle or scooter | An asset signal and a classic small-ticket loan purchase |

Livelihood comes from the survey's "household type" question (Q4.10), which is coded differently for rural and urban households. We merged the codes into five common groups. For urban self-employed households we used their industry code (NIC-2008 divisions 01-03 = farming, forestry, fishing) to separate farming from non-farm work.

**Deliberately left out of the segmentation:** religion and caste (social group). Using them to define who gets credit would be unfair lending and in practice off-limits. They are kept in the data only so we could check them later if needed; they are not in any segment profile. State is also left out (36 categories would swamp everything else), but the top states of each segment are listed in `outputs/step4_segment_top_states.csv`.

## What we did, step by step
1. **Built household features** (`src/09_build_segment_features.py`). We took livelihood, land, home, ration card, the household head's age, gender and education, internet use, items owned and online purchases from four raw files (Levels 02, 03, 04, 07, 11), with codes from the questionnaire PDF. No values are filled in: all the columns used had zero missing answers. Weighted national figures: 83.4% of households have at least one internet user, 96.9% own a mobile, 60.9% own a two-wheeler, 45.6% bought or paid for something online, and 37.9% paid online for services. These ownership and online figures have **not yet been checked** against a MoSPI publication, so treat them as our own tabulation.
2. **Wrote a k-prototypes solver** (`src/kproto.py`, about 100 lines of numpy) that uses survey weights. It keeps the project free of extra packages, as with the quantile-regression solver in Step 3.
3. **Tested the solver against `kmodes`** (`src/10a_test_kproto.py`, run in a separate Python environment, which has the package). On 20,000 households, for k = 4 and 6, both unweighted and weighted:
   - **From the same starting centres**, our solver always ends at an equal or lower cost. The two don't always land on the same answer, because kmodes moves one household at a time while ours moves all households together, so they can stop at different "good" answers.
   - **The decisive test:** we started kmodes at our final answer, and it didn't move a single household in all four cases (same cost to the paisa, agreement score 1.0). So both programs agree that our answer is a finished k-prototypes solution with the cost we report.
   - Our silhouette and agreement-score (ARI) functions give the same values as scikit-learn's.
4. **Chose the number of segments** (`src/10_choose_k.py`). We tried every k from 2 to 10. This took about 20 minutes, so it was run as a separate batch job on the same data file, the same arrangement as the Step 3 bootstrap. Seeds are fixed, so a re-run (`python3 src/10_choose_k.py`) gives the same numbers.

| k | Cost fall from adding this segment | Silhouette | Stability (average / worst of 10 re-draws) | Smallest segment | Agreement if gamma = 0.25 / 1.0 | Agreement if main list used |
|---|---|---|---|---|---|---|
| 2 | — | 0.380 | 0.98 / 0.96 | 37.8% | 0.91 / 0.85 | 0.87 |
| 3 | 16.1% | 0.343 | 0.87 / 0.38 | 19.9% | 0.87 / 0.71 | 0.76 |
| 4 | 12.5% | 0.372 | 0.92 / 0.88 | 13.9% | 0.89 / 0.66 | 0.41 |
| 5 | 10.2% | 0.317 | 0.74 / 0.50 | 12.4% | 0.69 / 0.61 | 0.39 |
| **6** | **8.1%** | **0.284** | **0.92 / 0.81** | **6.5%** | **0.85 / 0.74** | **0.38** |
| 7 | 6.0% | 0.291 | 0.93 / 0.81 | 4.6% | 0.83 / 0.49 | 0.49 |
| 8 | 4.4% | 0.286 | 0.66 / 0.56 | 4.0% | 0.84 / 0.47 | 0.34 |
| 9 | 4.4% | 0.281 | 0.63 / 0.46 | 1.8% | 0.66 / 0.62 | 0.34 |
| 10 | 3.8% | 0.255 | 0.57 / 0.45 | 1.4% | 0.49 / 0.51 | 0.37 |

   **Why 6:** (a) it's the last k where one more segment still cuts the cost by about 8%; after it the gains drop to 6% and then about 4%. (b) It's one of only three stable choices (k = 2, 4, 6/7 score above 0.9). (c) Every segment is at least 6.5% of households, big enough to size a market in Step 5. (d) The six groups make business sense. k = 4 scores better on silhouette and is the simpler fallback, but it merges the young urban singles and the older offline households into larger groups, and those two behave very differently for a lender. k = 7 adds a segment under 5% of households.

   **Silhouette** (from -1 to 1) asks: is each household clearly closer to its own segment than to the next one? 0.28 means the segments overlap. That's normal for household data, where incomes run smoothly into each other rather than in neat clumps. We say so openly and lean on stability instead.
5. **Final fit** (`src/11_segments_final.py`, about 40 seconds, 10 starts). It reproduced the k-selection run exactly (same cost, 644,717,681). Then it profiled the segments, made the EMI preview, and compared segments with spending groups.
6. **Charts and the Excel check** (`src/12_step4_charts.py`, `src/13_make_step4_excel_check.py`).

## Sensitivity: what moves the segments
- **Gamma.** With gamma at 0.25 or 1.0 instead of 0.5, the k = 6 grouping agrees with ours at 0.85 and 0.74. The broad shape survives, but the borders shift.
- **Main vs broad essentials list.** If we segment using the main list's essentials share, agreement drops to 0.38. The segments clearly depend on which list defines "load". That's expected, because the two lists treat travel, phone, clothes and toiletries very differently (Step 2). **Our choice:** keep the broad-list segments as the single segmentation for the project, and show main-list free cash *inside* the same segments as the upper bound (the "median free cash (main)" column above). That keeps one set of segments for Step 5 instead of two that can't be compared.

## Does segmenting beat sorting by spending? (`outputs/step4_segments_vs_spending_groups.csv`)
We split households into six equal groups by spending per person and compared them with the six segments. We asked how much of the household-to-household difference in free cash each grouping explains (weighted R²):

| What is being explained | 6 spending groups | 6 segments |
|---|---|---|
| Broad free cash, ₹ per household | 6.7% | 15.2% |
| Log of broad free cash (households with more than ₹0) | 6.2% | 20.2% |
| Broad free cash per person | 16.3% | 18.4% |

Segments do much better at the household level, which is the level that matters for an EMI, because they bring in household size and the essentials load. Per person the gain is small, because free cash per person mostly follows spending per person. Both groupings leave most of the variation unexplained: households are individual, and a lender still needs household-level checks. 652 households with zero or negative broad free cash are left out of the log row only.

## Alternatives considered
| Option | Why not (or not as the main method) |
|---|---|
| Turn categories into 0/1 columns and run k-means | Gives every category level its own dimension, so a 5-level variable silently weighs more than a yes/no one. The distances also stop meaning "same or different". k-prototypes handles categories natively. |
| Gower distance + hierarchical clustering | Needs a 2.6 lakh × 2.6 lakh distance table (about 68 billion pairs), far too big. Could be used on a sample as a cross-check. |
| Latent class / Gaussian mixture models | Gives each household a probability of belonging to each segment. Adds complexity the sizing question doesn't need. A good extension. |
| Rule-based segments (e.g. spending decile × rural/urban) | Simple and transparent, but Step 3 showed spending alone misses the essentials load. The comparison table above puts a number on that. |
| Include religion / caste | Not acceptable as a basis for credit decisions. Left out on purpose. |
| Include state | 36 categories would dominate the mismatch count. Reported in the profiles instead. |
| Separate segmentations for rural and urban | Possible, but one national set is easier to carry into the TAM/SAM/SOM funnel. Rural/urban is already a clustering input, and every segment comes out at least 69% rural or at least 69% urban anyway. |

## Problems and fixes
- **No clustering package in the project's environment.** We wrote `src/kproto.py` and tested it against `kmodes` (results above).
- **Choosing k takes about 20 minutes.** As in Step 3, it runs as a separate batch job; its results are `outputs/step4_choose_k.csv` and `outputs/step4_stability_draws.csv`.
- **Online-purchase answers read as zero.** On the first run, "paid online for services" came out at 0% for everyone. The cause: one raw file (Level 07) stores a ticked box as "1.0" while the others use "1". Fixed by reading both. The corrected figure is 37.9%. This didn't affect the segments, because online purchase isn't a clustering input.
- **Same start, different answer from kmodes.** Explained in step 3 above: the two programs update centres differently and can stop at different answers. Restarting kmodes at our answer shows ours is a proper finished solution.
- **Household size.** In 99.4% of households, the members listed in Section 3 match the household size at the food visit. The rest changed between visits (Step 1 handled this). We use the food-visit size everywhere, as before.
- **"Light-load" segment is partly lumpy durables.** Rather than hide it, we measured it (59% bought durables worth more than 10% of the budget) and put it in the segment's name.
- **Chart labels overlapped** on the segment map. We moved them above and below the bubbles.

## Files created
- `src/09_build_segment_features.py` → `data/hh_segment_features.csv` (one row per household, all segmentation and profile columns)
- `src/kproto.py` (solver), `src/10a_test_kproto.py` (test against kmodes, run in a separate Python environment)
- `src/10_choose_k.py` → `outputs/step4_choose_k.csv`, `outputs/step4_stability_draws.csv`
- `src/11_segments_final.py` → `data/hh_segments.csv` (**each household's segment, for Step 5**), `outputs/step4_segment_profiles.csv`, `outputs/step4_segment_centres.json`, `outputs/step4_segment_top_states.csv`, `outputs/step4_emi_preview_by_segment.csv`, `outputs/step4_segments_vs_spending_groups.csv`, `outputs/step4_run_log.txt`
- `src/12_step4_charts.py` → `step4_chart1_choosing_k.png`, `step4_chart2_segment_map.png`, `step4_chart3_free_cash_by_segment.png`, `step4_chart4_emi_preview_by_segment.png`
- `src/13_make_step4_excel_check.py` → `outputs/step4_excel_check.xlsx` (built locally from the household data; not shared) (about 7 MB)

## Sources
- Data and codes: MoSPI HCES 2023-24 unit-level data; questionnaire `raw/documentation/HCES2023-24_Vol_II-2.pdf` (Q4.6-Q4.12, Q4.17, Q4.29, Section 3 codes).
- Method: Huang, Z. (1997), "Clustering large data sets with mixed numeric and categorical values", *Proceedings of the First Pacific-Asia Conference on Knowledge Discovery and Data Mining*; Huang, Z. (1998), "Extensions to the k-means algorithm for clustering large data sets with categorical values", *Data Mining and Knowledge Discovery*; Arthur, D. and Vassilvitskii, S. (2007), "k-means++: the advantages of careful seeding" (starting centres); Rousseeuw, P. (1987), "Silhouettes", *Journal of Computational and Applied Mathematics*; Hubert, L. and Arabie, P. (1985), "Comparing partitions", *Journal of Classification* (adjusted Rand index); de Vos, N. J., `kmodes` Python package (version 0.12.2), used for testing.
