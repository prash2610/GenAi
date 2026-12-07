
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# 1. Project configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
PAPER_INPUT_DIR = PROJECT_ROOT / "outputs" / "model_inputs"
PROMPT_DIR = PROJECT_ROOT / "prompts"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "results"

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Please check your .env file."
    )


# --------------------------------------------------
# 2. Gemini client
# --------------------------------------------------

client = genai.Client(api_key=API_KEY)


# --------------------------------------------------
# 3. Retry handling for temporary API errors
# --------------------------------------------------

def generate_with_retry(prompt, max_attempts=4):
    """
    Generate a response using Gemini.
    Retry temporary server or rate-limit errors.
    """

    for attempt in range(1, max_attempts + 1):

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    response_mime_type="application/json"
                )
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response

        except Exception as error:

            error_message = str(error).upper()

            temporary_errors = [
                "503",
                "429",
                "500",
                "502",
                "504",
                "UNAVAILABLE",
                "RESOURCE_EXHAUSTED",
                "INTERNAL"
            ]

            is_temporary = any(
                code in error_message
                for code in temporary_errors
            )

            if is_temporary and attempt < max_attempts:

                wait_seconds = 10 * (2 ** (attempt - 1))

                print(
                    f"[RETRY] Temporary Gemini error. "
                    f"Attempt {attempt}/{max_attempts}. "
                    f"Waiting {wait_seconds} seconds..."
                )

                time.sleep(wait_seconds)

            else:
                raise


# --------------------------------------------------
# 4. Load paper text
# --------------------------------------------------

def load_paper_text(pair, paper):
    """
    Load the prepared text for one paper.
    Example: pair1/paper_a.txt
    """

    file_path = PAPER_INPUT_DIR / pair / f"{paper}.txt"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Paper input not found: {file_path}"
        )

    return file_path.read_text(encoding="utf-8")


# --------------------------------------------------
# 5. Load prompt template
# --------------------------------------------------

def load_prompt(strategy):
    """
    Load the selected prompting strategy.
    """

    prompt_path = PROMPT_DIR / f"{strategy}.txt"

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_path}"
        )

    return prompt_path.read_text(encoding="utf-8")


# --------------------------------------------------
# 6. Validate Gemini JSON response
# --------------------------------------------------

def validate_response(result):
    """
    Check whether the model response contains
    the required fields and a valid conflict type.
    """

    required_fields = [
        "conflicting_claim",
        "conflict_type",
        "explanation"
    ]

    allowed_types = [
        "contradictory_results",
        "methodological_disagreement",
        "replication_failure",
        "definition_scope_mismatch",
        "effect_size_disagreement",
        "outdated_information"
    ]

    if not isinstance(result, dict):
        raise ValueError("Response must be a JSON object.")

    for field in required_fields:
        if field not in result:
            raise ValueError(
                f"Missing required field: {field}"
            )

    if result["conflict_type"] not in allowed_types:
        raise ValueError(
            f"Invalid conflict type: {result['conflict_type']}"
        )

    for field in required_fields:
        if not isinstance(result[field], str) or not result[field].strip():
            raise ValueError(
                f"Field '{field}' must be a non-empty string."
            )

    return True


# --------------------------------------------------
# 7. Run one experiment
# --------------------------------------------------

def run_experiment(pair, strategy):
    """
    Run one paper pair using one prompting strategy.

    Existing output files are skipped to avoid
    unnecessary API calls and preserve previous results.
    """

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / f"{pair}_{strategy}.json"

    # Skip experiments that already have an output
    if output_path.exists():
        print(
            f"[SKIPPED] Already completed: "
            f"{pair} | {strategy}"
        )
        return "skipped"

    print("\n" + "=" * 60)
    print(f"Running: {pair} | {strategy}")
    print("=" * 60)

    # Load paper texts
    paper_a = load_paper_text(pair, "paper_a")
    paper_b = load_paper_text(pair, "paper_b")

    # Load prompt template
    prompt_template = load_prompt(strategy)

    # Insert paper texts into prompt
    prompt = prompt_template.format(
        paper_a=paper_a,
        paper_b=paper_b
    )

    # Call Gemini
    response = generate_with_retry(prompt)

    # Parse JSON response
    try:
        result = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {error}"
        )

    # Validate response
    validate_response(result)

    # Save output and experiment metadata
    output_data = {
        "pair_id": pair,
        "strategy": strategy,
        "model": MODEL,
        "temperature": 0.2,
        "result": result
    }

    output_path.write_text(
        json.dumps(output_data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"[SUCCESS] Saved: {output_path.name}")

    return "success"


# --------------------------------------------------
# 8. Main experiment runner
# --------------------------------------------------

def main():

    pairs = [
        "pair1",
        "pair2",
        "pair3"
    ]

    strategies = [
        "zero_shot",
        "structured_comparison"
    ]

    successful = 0
    skipped = 0
    failed = 0

    total = len(pairs) * len(strategies)

    print("\nScientific Conflict Detection")
    print("Model:", MODEL)
    print("Total experiments:", total)

    try:

        for pair in pairs:

            for strategy in strategies:

                try:

                    status = run_experiment(
                        pair,
                        strategy
                    )

                    if status == "success":
                        successful += 1

                    elif status == "skipped":
                        skipped += 1

                except Exception as error:

                    failed += 1

                    print(
                        f"[FAILED] {pair} | {strategy}"
                    )

                    print("Reason:", error)

    finally:
        client.close()

    # Final summary
    print("\n" + "=" * 60)
    print("EXPERIMENT SUMMARY")
    print("=" * 60)

    print(f"Total experiments: {total}")
    print(f"New successful runs: {successful}")
    print(f"Previously completed (skipped): {skipped}")
    print(f"Failed runs: {failed}")

    print("=" * 60)

    if successful + skipped == total:
        print("All six experiments have completed successfully.")
    else:
        print("Some experiments are still incomplete.")


# --------------------------------------------------
# 9. Execute
# --------------------------------------------------

if __name__ == "__main__":
    main()
