# Assignment 1 – Detecting Scientific Conflicts with Prompting

**Course:** Engineering with Generative AI  
**Semester:** Winter Semester 2026/27

## 1. Project Overview

This project investigates whether Large Language Models (LLMs) can identify and classify scientific conflicts between two research papers using their abstracts.

Three pairs of scientific papers from different domains were selected:

1. **Software Vulnerability Detection** – Deep learning approaches for detecting software vulnerabilities.
2. **Cosmology** – Differences in measurements of the Hubble constant.
3. **Psychology** – The relationship between violent video game engagement and adolescent aggression.

The papers were selected with assistance from web searches and ChatGPT. Different research domains were chosen to examine how an LLM performs across different scientific fields.

## 2. Experimental Setup

The experiments use the Google Gemini API with the model `gemini-3.5-flash-lite`.

Two prompting strategies are compared:

- **Zero-shot prompting:** The model identifies and classifies disagreements without examples.
- **Structured comparison prompting:** The model follows explicit steps to compare the papers and classify their disagreements.

Only the abstracts of the selected papers are provided to the model. Both strategies use identical inputs for each paper pair.

**Experiment configuration:**
- Model: `gemini-3.5-flash-lite`
- Provider: Google Gemini API
- Temperature: 0.2
- Paper pairs: 3
- Prompting strategies: 2
- Total experiments: 6

The model returns JSON containing:
- `conflicting_claim`
- `conflict_type`
- `explanation`

Six conflict categories are considered: contradictory results, methodological disagreement, replication failure, definition/scope mismatch, effect-size disagreement, and outdated information.

## 3. Project Structure

```text
assignment-1/
│
├── data/
│   ├── pair1.json
│   ├── pair2.json
│   └── pair3.json
│
├── papers/
│   ├── pair1/
│   │   ├── paper_a.pdf
│   │   └── paper_b.pdf
│   ├── pair2/
│   │   ├── paper_a.pdf
│   │   └── paper_b.pdf
│   └── pair3/
│       ├── paper_a.pdf
│       └── paper_b.pdf
│
├── prompts/
│   ├── zero_shot.txt
│   └── structured_comparison.txt
│
├── outputs/
│   ├── extracted/
│   ├── model_inputs/
│   └── results/
│
├── src/
│   ├── extract_papers.py
│   └── testPapers.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## 4. Requirements

- Python 3.10 or later
- Google Gemini API key
- Internet connection for API access

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## 5. API Configuration

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace `your_gemini_api_key` with your own Gemini API key.

**Important:** Never commit your `.env` file or expose your API key.

## 6. Running the Experiments

Activate your Python virtual environment and install the dependencies.

Run the experiment script:

```bash
python src/testPapers.py
```

The script executes both prompting strategies across all three paper pairs. Existing result files are skipped to avoid unnecessary API calls.

The results are saved as JSON files in:

```text
outputs/results/
```

Expected output files:

```text
pair1_zero_shot.json
pair1_structured_comparison.json
pair2_zero_shot.json
pair2_structured_comparison.json
pair3_zero_shot.json
pair3_structured_comparison.json
```

## 7. Evaluation

The generated results are manually evaluated against the gold labels stored in the `data/` directory.

The evaluation considers:
- Correctness of conflict-type classification.
- Correctness of the identified conflicting claim.
- Explanation quality, scored from 1 to 5.

The evaluation results and a detailed failure-case discussion are presented in the assignment report.

## 8. Limitations and Future Work

The experiments use only paper abstracts. Although abstracts can reveal broad disagreements, they may omit important methodological details, statistical analyses, assumptions, and supporting evidence.

Assignment 2 will revisit this limitation using Retrieval-Augmented Generation (RAG) to retrieve relevant information from full scientific papers.

## 9. AI Tool Disclosure

- **ChatGPT:** Assisted with paper-topic discovery, coding, debugging, and report preparation.
- **Google Gemini API:** Used to perform the scientific conflict-detection experiments.
- **Web searches:** Used to discover and investigate relevant scientific papers.

The gold labels and evaluation were manually prepared and reviewed by the author.

---

**Assignment 1 – Engineering with Generative AI**