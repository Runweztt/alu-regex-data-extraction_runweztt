# alu-regex-data-extraction_runweztt

A python script that reads a raw text file and pulls out emails, urls, phone numbers and credit card numbers using regex. It also blocks lines that look like sql injection or xss before extracting anything.

## How to run

Make sure you're in the project root folder, not inside src.

```bash
python src/main.py
```

Output gets written to `output/sample-output.json`.

## Structure

```
alu-regex-data-extraction_runweztt/
├── input/
│   └── raw-text.txt
├── src/
│   └── main.py
├── output/
│   └── sample-output.json
└── README.md
```

## What it extracts

- **Emails** — sorted into alu official, alumni, si, and external
- **URLs** — http and https only, strips trailing punctuation
- **Phone numbers** — handles international formats like +250-788-123-456
- **Credit cards** — validated with luhn algorithm, output is masked (last 4 digits only)

## Security

Before anything runs, every line gets checked for sql injection and xss. If a line matches it gets skipped and printed as a warning. The extractors only ever see the clean lines.

Card numbers are never stored in full, only the masked version shows in the output.

## ALU emails

There are 3 tiers — si, alumni, and official. They all share the alueducation.com domain so the check goes from most specific to least specific, otherwise alumni emails would get misclassified as official.