# LLM Evaluation Pipeline

Rubric-based LLM evaluation pipeline tracking relevance, correctness, completeness, and hallucination detection with SQL persistence.

## Features

- SQLite database for tracking prompts, runs, and scores
- Rubric-based evaluation (relevance, correctness, completeness, hallucination)
- Heuristic evaluation with keyword checks
- Pluggable LLM judge interface
- Evaluation reporting and analytics
- Command-line scripts for all operations

## Evaluation Rubric

| Metric | Description | Score Range |
|--------|-------------|-------------|
| **Relevance** | How relevant is the response to the prompt? | 0.0 - 1.0 |
| **Correctness** | Is the information factually correct? | 0.0 - 1.0 |
| **Completeness** | Does the response fully address the prompt? | 0.0 - 1.0 |
| **Hallucination** | Does the response contain fabricated information? | Boolean flag |

## Quick Start

### Setup Database

```bash
python scripts/init_db.py
```

### Add a Prompt and Run

```bash
python scripts/add_run.py \
  --prompt "What is machine learning?" \
  --model "gpt-3.5-turbo" \
  --response "Machine learning is a subset of AI..."
```

### Evaluate a Run

```bash
python scripts/evaluate.py --run-id 1
```

### Generate Report

```bash
python scripts/report.py
```

## Database Schema

### prompts
- `id` (INTEGER PRIMARY KEY)
- `prompt` (TEXT)
- `created_at` (TIMESTAMP)

### runs
- `id` (INTEGER PRIMARY KEY)
- `prompt_id` (INTEGER, FOREIGN KEY)
- `model_name` (TEXT)
- `response_text` (TEXT)
- `created_at` (TIMESTAMP)

### scores
- `id` (INTEGER PRIMARY KEY)
- `run_id` (INTEGER, FOREIGN KEY)
- `relevance` (REAL)
- `completeness` (REAL)
- `correctness` (REAL)
- `hallucination_flag` (BOOLEAN)
- `notes` (TEXT)
- `created_at` (TIMESTAMP)

## Example Evaluation Output

```
Run ID: 1
Model: gpt-3.5-turbo
Prompt: What is machine learning?

Scores:
- Relevance: 0.95
- Correctness: 0.90
- Completeness: 0.85
- Hallucination: False

Notes: Response accurately defines machine learning with good examples.
```

## Usage Guide

1. **Initialize Database**: Run `init_db.py` to create the SQLite database
2. **Add Runs**: Use `add_run.py` to record LLM responses
3. **Evaluate**: Use `evaluate.py` to score runs based on the rubric
4. **Report**: Use `report.py` to generate evaluation reports

## License

MIT License
