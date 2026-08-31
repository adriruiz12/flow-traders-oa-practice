# Flow Traders OA Practice

An **unofficial local practice simulator** for Flow Traders-style online assessments.

> **Disclaimer:** This project is not affiliated with, endorsed by, or connected to Flow Traders or TradingInterview. It does not contain, reproduce, scrape, or distribute proprietary assessment questions. Questions are generated locally from general arithmetic and number-sequence patterns.

## Vibe-coded disclosure

This project was initially **vibe-coded with ChatGPT-5.6 Sol (w/ high thinking)**.

The implementation was built iteratively with AI assistance and then refined through repeated manual testing, UX changes, bug fixes, and difficulty adjustments. Treat it like any small open-source practice tool: useful and inspectable, but not an authoritative implementation of any company's assessment.

## What it includes

### Mental Math
- 60 questions
- 6 minutes
- +1 correct / -1 wrong / 0 unanswered
- no skipping
- no going back
- multiple choice
- integer and decimal multiplication
- decimal division
- missing operands
- percentages and reverse percentages
- fractions

### Sequences
- 26 questions
- 25 minutes
- +1 correct / -1 wrong / 0 unanswered
- free navigation
- multiple choice
- arithmetic and geometric progressions
- growing and square-number differences
- alternating rules and operations
- multiply-and-add / multiply-and-subtract
- interleaved sequences
- Fibonacci- and Pell-style recurrences
- rising multipliers
- prime-number differences
- product recurrences
- cubic patterns

The question family/pattern is **hidden while solving**, so the UI does not reveal the intended trick.

## Persistent mistake training

Progress is stored locally in:

```text
flow_traders_progress.json
```

The file is created automatically next to the Python script.

After a full test, the app stores:
- wrong answers;
- unanswered questions;
- category-level statistics;
- session history.

### Test de fallos

Mental Math and Sequences have separate saved-error banks.

In `Test de fallos`:
- a **correct answer removes the saved mistake immediately**;
- a wrong answer keeps it active;
- the JSON is saved immediately after each answer;
- the session ends automatically after every mistake in that session has been answered.

### Practice weak types

This mode generates **fresh questions** from your weakest historical categories, rather than simply repeating the exact same saved questions.

## Requirements

- Python 3.10+ recommended
- no third-party Python packages
- `tkinter` (included with most standard Python installations)

## Run

```bash
python flow_traders_oa_practice.py
```

On some Windows installations:

```bash
py flow_traders_oa_practice.py
```

## Repository structure

```text
flow-traders-oa-practice/
├── flow_traders_oa_practice.py
├── README.md
├── LICENSE
└── .gitignore
```

After first launch:

```text
flow_traders_progress.json
```

This file is ignored by Git so personal scores and mistake history are not committed.

## Privacy

Everything runs locally. The application:
- makes no network requests;
- uploads no results;
- requires no account;
- stores progress only in the local JSON file.

## Scope

This tool aims to reproduce the **practice format and pacing**, not proprietary content. Assessment formats can change, so simulator scores should not be treated as an official prediction of real assessment performance.

## Contributing

Pull requests are welcome, especially for:
- better distractor generation;
- additional non-ambiguous sequence families;
- difficulty calibration;
- UI improvements;
- generated-question validation;
- bug fixes.

Please do **not** submit proprietary, leaked, recalled, scraped, or copyrighted assessment questions.

## License

This project is licensed under the **PolyForm Noncommercial License 1.0.0**.

You may use, study, modify, and redistribute the software for permitted **non-commercial purposes** under the license terms.

**Commercial use is not permitted.** In particular, you may not take this code and sell it, include it in a paid product or service, or otherwise use it for a commercial purpose under this license.

A separate commercial license may be granted by the copyright holder on different terms.

Official license terms:

https://polyformproject.org/licenses/noncommercial/1.0.0

See [`LICENSE`](LICENSE) for the repository's license notice.

> Note: because commercial use is restricted, this repository is source-available rather than OSI-approved open source.
