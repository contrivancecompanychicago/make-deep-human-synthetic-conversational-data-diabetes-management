# Make DEEP Human Personalized GLP-1 Nutritional Gummy Research
MDHP-GLP1-001 · v0.1 | Eric Hilary Smith Sr. | UIC_PAVLS Virtual Laboratory

Synthetic interviews only. Study preferences, access and feasibility. No clinical use or efficacy inference. This protocol creates no treatment orders. Keep medication decisions outside the simulation. No human records, real identifiers or credentials.

## Start with the audit
Open study/snapshot/inventory.csv and missingness.csv. Blank CSV cells and JSON/SQLite nulls mean unknown or uncollected. Each row’s synthetic status covers all fields. Zero is a value. The 41 source rows do not represent 41 unique participants. No group assignments, outcomes, assumptions or new interview responses were generated.

- 16 Netherlands biographies numbered Persona No. 1–16, with local NL aliases. 256 original dialogue blocks remain separate. The 43 distinct metadata objects are in case_review, outside the inventory. Repeated names, different attributes and no reliable shared ID prevent linking by name or position. Background dialogues are not baseline measurements.
- 16 SYN-CHI slots in the Chicago study guide define a type 2 diabetes exercise by demographic group. Only 03, 07 and 10 have individual dialogue snippets in the guide. Do not infer sites or crosswalk to the Netherlands by sequence.
- 8 focus-group profiles SYN-01 through SYN-08 use rehearsal names and prewritten behavior prompts. They are separate from the Chicago template. Scripted stages are not observations.
- Prior intake Case 01 Denise Carter, 54, Austin has a missed diabetes visit and fictional Trilogy setting. A link to SYN-CHI-01 is possible but unconfirmed. Keep the shared name with SYN-03, 67, West Garfield Park, prediabetes as a separate role. Never blend histories. The focus group's 62+ rule does not apply to this adult module.

Missingness describes exported fields, not every mention in unstructured material. Sex remains missing where only gender labels are available. The intake does not specify diabetes type. Medication history contains biography excerpts, not a reconciled medication list. NL heights and weights are source-specific transcriptions, including approximate values in profiles 3, 5 and 16. Feet/inches × 2.54 inches-to-cm conversion applies after converting feet to inches, and pounds × 0.45359237 gives kg. Check source wording before use. BMI was not imputed. No race, income or individual health values were inferred from geography.

## Rehearsal
Eric asks one question at a time. Respond as the selected fictional patient, answer only that question, then stop. Prior dialogue is context only. Unknowns stay unknown. No automatic consent or completion. Use topics in glp1.TOPICS in any order. Keep answers about finances optional. Record each turn separately in a working copy. Do not infer scores from free text. No scales are validated here.

Track A explores nutrition, access, taste, texture, supplement budget, preferences and willingness under a prescribed-medication scenario. Use A usual habits, B gummy, C prescribed GLP-1 medication, D both as neutral vignettes only. Do not treat any vignette as actual exposure. Track B is an empty computational evidence register for dietary ingredients, units, endogenous response endpoints and references. It does not predict effects. Use assumptions separately and require an explicit assumption and scenario for any future fictional outcome. No evidence of increased GLP-1, glucose reduction or weight loss follows from this exercise.

The Chicago Health Atlas client in code/health_atlas is optional for area context only. Temple of TRANCE, TRANCEFormation, MUCHA and Nourished are conceptual references only. No live services or confidential records are imported.

## Run
From the repository root run python research/mdhp_glp1_001/glp1.py new_study. From the expanded download run python glp1.py new_study --repo data_repo. Choose a fresh folder each time. The module uses the Python standard library. Review the hard-coded extraction map before changing the source version.

In Colab, extract the ZIP, switch to its root, then run
```python
import pandas as pd, sqlite3, glp1
from pathlib import Path
db=Path('study/study.sqlite')
with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as c:
    print(pd.read_sql_query("select * from inventory where patient_id='Case 01'",c))
print(pd.read_csv('study/snapshot/missingness.csv').head())
print(glp1.TOPICS)
# After the interviewer supplies a question and receives a fictional answer
# glp1.record_turn(db,'Case 01',topic,question,answer,'YYYY-MM-DD',synthetic=True)
# glp1.export(db,'fresh_snapshot')
```
Interview rows append. They never update original patient values. Baseline interview_date displays the latest logged date. Keep earlier exports. Use study.json as a mapping of table names to lists, including empty lists for unused tables. Empty CSV files have headers.

## Provenance
Original synthetic dataset by Stergios Ntanavaras, Maaike H. T. de Boer and Piek Vossen, A Synthetic Conversational Dataset for Type 2 Diabetes Management, DOI 10.63317/3cbhekpxj33y. Data CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Derived tables add aliases, metric conversions and excerpts. Original repository https://github.com/contrivancecompanychicago/make-deep-human-synthetic-conversational-data-diabetes-management at c7dffa721066b58580e9a35eb405622659b34df3. Chicago sources include the project study guide, Synthetic_Personas.csv, Focus_Group_Rehearsal.md and previous fictional intake and focus-group exchanges. The original conversations remain unchanged at their sources. No prior utterance counts as a new response.
