import json
import time
from decimal import Decimal
from pathlib import Path

from src.db import run_query
from src.text_to_sql import generate_sql
from src.validator import validate_sql

HERE = Path(__file__).parent


def normalize(rows):
    out = []
    for row in rows:
        vals = [
            round(float(v), 2) if isinstance(v, (Decimal, float, int)) else v
            for v in row
        ]
        out.append(tuple(sorted(vals, key=str)))
    return sorted(out, key=str)


def generate_with_retry(question, tries=3):
    for _ in range(tries):
        try:
            return generate_sql(question)
        except Exception as e:
            print("   retry:", str(e)[:100])
            time.sleep(20)
    return None


def main():
    questions = (
        json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
        + json.loads((HERE / "questions_extra.json").read_text(encoding="utf-8"))
        + json.loads((HERE / "questions_tricky.json").read_text(encoding="utf-8"))
    )
    results = []
    passed = 0

    for item in questions:
        print(f"\n[{item['id']}] {item['question']}")
        status, error, ai_sql = "FAIL", "", None
        try:
            _, gold_rows = run_query(validate_sql(item["gold_sql"]), max_rows=1000)
            ai_sql = generate_with_retry(item["question"])
            if ai_sql is None:
                error = "AI call failed"
            else:
                _, ai_rows = run_query(validate_sql(ai_sql), max_rows=1000)
                valid = [normalize(gold_rows)]
                for alt in item.get("gold_alt", []):
                    _, alt_rows = run_query(validate_sql(alt), max_rows=1000)
                    valid.append(normalize(alt_rows))
                if normalize(ai_rows) in valid:
                    status = "PASS"
                else:
                    error = "Results do not match"
        except Exception as e:
            error = str(e)[:200]

        if status == "PASS":
            passed += 1
        print("  ", status, error)
        results.append(
            {
                "id": item["id"],
                "difficulty": item["difficulty"],
                "question": item["question"],
                "status": status,
                "error": error,
                "ai_sql": ai_sql,
            }
        )
        time.sleep(4)

    total = len(questions)
    print(f"\nAccuracy: {passed}/{total} = {passed / total * 100:.0f}%")
    (HERE / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()