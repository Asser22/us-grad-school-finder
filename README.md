# US Grad School Finder

Build a shortlist of US universities for a master's or PhD in computer science, AI or data science, from the U.S. Department of Education's open data instead of ranking blogs.

It pulls every school that awards graduate degrees from the [College Scorecard](https://collegescorecard.ed.gov/data/), keeps the ones with computing programs at the master's or PhD level, and filters them by state, tuition, public or private, and GRE policy. A ready-made list of 92 schools whose CS programs did not require the GRE (checked September 2024) is in [`data/`](data/no_gre_cs_shortlist_2024.json).

## Quick start

You need Python 3.9 or newer and a free API key from [api.data.gov/signup](https://api.data.gov/signup/) (it arrives by email in a minute).

```sh
git clone https://github.com/Asser22/us-grad-school-finder
cd us-grad-school-finder
python3 -m pip install -r requirements.txt
export SCORECARD_API_KEY=your_key_here
```

Then build your list in four steps:

```sh
python3 -m gradfinder fetch                                        # every US school that awards graduate degrees
python3 -m gradfinder filter --states CA,NY,MA --max-tuition 45000 # narrow them down
python3 -m gradfinder programs shortlist.json --phd-only           # keep schools with a CS, AI or data PhD
python3 -m gradfinder table programs.json --csv > my_schools.csv   # open it in Excel or Google Sheets
```

Want to start from the 2024 no-GRE list instead? Skip `fetch`:

```sh
python3 -m gradfinder filter data/no_gre_cs_shortlist_2024.json --ownership Public
python3 -m gradfinder table shortlist.json
```

## Filters

| Option | What it does |
| --- | --- |
| `--states CA,TX` | Only these states |
| `--ownership Public` | `Public`, `Private Non-Profit` or `Private For-Profit` (comma-separated) |
| `--max-tuition 40000` | Out-of-state tuition per year, in USD. International students pay this rate at public schools |
| `--min-cs-share 0.05` | At least this share of the school's degrees are in computer science |
| `--gre my_gre.csv` | Keep only schools you marked GRE `optional` or `not accepted`. Start from [`data/gre_template.csv`](data/gre_template.csv) |
| `--keep-single-gender` | Keep men-only and women-only colleges (dropped by default) |
| `programs --phd-only` | Keep only schools with a doctoral program in computing |

"Computing" means these CIP codes: 11 (all computer and information sciences, which includes AI), 14.09 computer engineering, 30.08 math and computer science, 30.30 computational science, 30.70 data science and 30.71 data analytics.

## What matters when you apply

The short version.

1. **Pick people, not rankings.** For a PhD you join a lab. Read two or three recent papers from each professor you list and name them in your statement. [CSRankings](https://csrankings.org/) shows who publishes where by research area.
2. **Funding.** Most CS PhD offers in the US come with a tuition waiver and a stipend through a research or teaching assistantship. Master's degrees are usually self-funded. Ask each department how TA positions are assigned.
3. **Timeline.** Most fall-entry deadlines fall between early December and mid January. Start in August: shortlist by September, ask recommenders by October, submit by December.
4. **Documents.** Statement of purpose, CV, transcripts, three recommendation letters and, for most international applicants, TOEFL or IELTS scores. Letters from people who supervised your research count most.
5. **Check every rule on the department's own page.** GRE policies, English test minimums, fees and fee waivers change every year. Treat the data in this repository as a starting point, not as the answer.

## Tests

```sh
python3 -m pip install pytest
python3 -m pytest
```

The tests cover the filters and run offline.

## Data source and license

School data comes from the [College Scorecard API](https://collegescorecard.ed.gov/data/api-documentation/), published by the U.S. Department of Education. Code is under the MIT License.
