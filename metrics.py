import csv
import json
import re
import subprocess
import sys
from pathlib import Path

RESULTS = Path(sys.argv[1] if len(sys.argv) > 1 else "KG_RAG/Results")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else ".")


from docx import Document

def docx_text(path):
    doc = Document(path)

    lines = []

    # Extract paragraphs
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            lines.append(paragraph.text)

    # Extract tables
    for table in doc.tables:
        for row in table.rows:
            lines.append(
                " | ".join(cell.text.strip() for cell in row.cells)
            )

    return "\n".join(lines)

def load_rag_only():
    answers, current, expected = {}, None, 1
    for line in docx_text(RESULTS / "RAG results.docx").split("\n"):
        if re.match(rf"^{expected}\. .*\?\s*$", line):
            current = expected
            answers[current] = []
            expected += 1
        elif current:
            answers[current].append(line)
    return {k: "\n".join(v).strip() for k, v in answers.items()}


def load_kg_rag():
    text = (RESULTS / "kg+rag_responses_final.txt").read_text(encoding="utf-8").replace("\r", "")
    parts = re.split(r"={80}\nQUERY (\d+)\n={80}\n", text)
    out = {}
    for i in range(1, len(parts), 2):
        body = parts[i + 1].split("RESPONSE:\n", 1)[1]
        out[int(parts[i])] = body.split("--------------------")[0].strip("\n")
    return out


def load_expected():
    text = docx_text(RESULTS / "Expected_Answers.docx")
    out = {}
    for n in range(1, 21):
        m = re.search(rf"CQ{n:02d}\..*?(?=CQ{n + 1:02d}\.|\Z)", text, re.S)
        out[n] = m.group(0)
    return out


LABELS = {  
    "RAG only": (0, 6, 14),
    "KG only": (16, 2, 2),
    "KG + RAG": (18, 1, 1),
}


def label_scores():
    rows = []
    for system, (m, p, n) in LABELS.items():
        total = m + p + n
        rows.append({
            "system": system, "match": m, "partial": p, "no_match": n,
            "accuracy_%": round(100 * m / total, 1),                  # strict: Match only
            "lenient_%": round(100 * (m + p) / total, 1),             # Match + Partial
            "weighted_%": round(100 * (m + 0.5 * p) / total, 1),      # Match=1, Partial=0.5
        })
    return rows


UNITS = [  # CQ1: units that make up WSU
    ("Raj Soin College of Business", r"raj soin"),
    ("College of Engineering and Computer Science", r"engineering and computer science"),
    ("College of Health, Education, and Human Services", r"health, education, and human services"),
    ("College of Liberal Arts", r"liberal arts"),
    ("College of Science and Mathematics", r"science and mathematics"),
    ("Boonshoft School of Medicine", r"boonshoft"),
    ("School of Graduate Studies", r"graduate studies|graduate school"),
    ("Lake Campus", r"lake campus"),
]
CHEHS = [  # CQ4: schools (4, as named in the college overview) + departments (4)
    ("School of Education and Leadership", r"^(school of )?education and leadership"),
    ("Nursing, Kinesiology, and Health Sciences", r"nursing, kinesiology|^school of (health and exercise|nursing)|^(health and exercise sciences|nursing)$"),
    ("School of Professional Psychology", r"^(school of )?professional psychology"),
    ("School of Social Work and Human Services", r"^(school of )?social work and human services"),
    ("Leadership Studies in Education and Organizations Dept", r"^(department of )?leadership studies"),
    ("Teacher Education Dept", r"^(department of )?teacher education"),
    ("Human Services Dept", r"^(department of )?human services( department)?$"),
    ("Social Work Dept", r"^(department of )?social work( department)?$"),
]
DIVISIONS = [  # CQ5 and CQ9: the six divisions of the Office of the Provost
    ("Academic Affairs", r"academic affairs"),
    ("Adult and Online Learning", r"adult and online"),
    ("Accreditation and Assessment", r"accreditation"),
    ("Faculty Affairs", r"faculty affairs"),
    ("Curricular and Strategic Initiatives", r"curricular and strategic"),
    ("Research and Innovation", r"research and innovation"),
]
POLICIES_Q12 = ["3010", "3430", "3420", "3710", "3720", "14510"]
POLICIES_Q14 = ["6370", "9510", "14460", "14420"]


def lines_matching(text, pattern, group=1, flags=re.M):
    return [m.group(group).strip(" *:;.") for m in re.finditer(pattern, text, flags)]


def policy_numbers(text):
    nums = set(re.findall(r"Polic(?:y|ies) (\d{3,5})\b", text))
    nums |= set(re.findall(r"(?<=, )(\d{3,5})(?= \()", text))   # lists like "5220 (...), 5240 (...)"
    return sorted(nums)


def dollar_values(text):
    vals = {v.strip(",.") for v in re.findall(r"\$\s?([\d,]+(?:\.\d+)?)", text)}
    return sorted(vals)


EXTRACT = {
    # top-level numbered lines only: the nested school list ends with ';' or '.'
    ("RAG only", 1): lambda t: lines_matching(t, r"^\d+\. ([^\n]*[^;.\n])$"),
    ("KG + RAG", 1): lambda t: lines_matching(t, r"^\d+\.\s+\*\*(.+?)\*\*"),
    ("RAG only", 4): lambda t: lines_matching(t, r"^\d+\. (.+)$"),
    ("KG + RAG", 4): lambda t: lines_matching(t, r"^\* \*\*(.+?)\*\*") +
                              [x for x in lines_matching(t, r"^\t\+ (.+)$") if not x.startswith("(")],
    ("RAG only", 5): lambda t: lines_matching(t, r"^\d+\. (.+)$"),
    ("KG + RAG", 5): lambda t: lines_matching(t, r"^\* \*{0,2}([^*:\n]+?)\*{0,2}(?::.*)?$"),
    ("RAG only", 9): lambda t: lines_matching(t, r"^\*\*(.+?):\*\*"),
    ("KG + RAG", 9): lambda t: lines_matching(t, r"^\* \*\*(.+?)\*\*"),
}


def prf(correct, given, gold_found, gold_total):
    p = correct / given if given else 0.0
    r = gold_found / gold_total if gold_total else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def score_named_list(items, gold):
    correct, found = 0, set()
    flags = []
    for it in items:
        hit = [g for g, rx in gold if re.search(rx, it, re.I)]
        flags.append(bool(hit))
        correct += bool(hit)
        found.update(hit)
    return prf(correct, len(items), len(found), len(gold)), flags


def score_values(items, gold_values):
    gold = set(gold_values)
    flags = [i in gold for i in items]
    found = gold & set(items)
    return prf(sum(flags), len(items), len(found), len(gold)), flags


def main():
    rag, kgrag, expected = load_rag_only(), load_kg_rag(), load_expected()
    answers = {"RAG only": rag, "KG + RAG": kgrag}

    part1 = label_scores()

    tasks = [  # (question, kind, gold)
        (1, "units", UNITS), (4, "schools+depts", CHEHS), (5, "divisions", DIVISIONS),
        (9, "divisions", DIVISIONS), (12, "policy numbers", POLICIES_Q12),
        (14, "policy numbers", POLICIES_Q14), (17, "dollar values", None), (18, "dollar values", None),
    ]
    per_q, detail = [], []
    for q, kind, gold in tasks:
        for system in ("RAG only", "KG + RAG"):
            text = answers[system][q]
            if kind in ("units", "schools+depts", "divisions"):
                items = EXTRACT[(system, q)](text)
                (p, r, f), flags = score_named_list(items, gold)
                gold_n = len(gold)
            elif kind == "policy numbers":
                items = policy_numbers(text)
                (p, r, f), flags = score_values(items, gold)
                gold_n = len(gold)
            else:
                gold_vals = dollar_values(expected[q])
                items = dollar_values(text)
                (p, r, f), flags = score_values(items, gold_vals)
                gold_n = len(gold_vals)
            per_q.append({"CQ": f"CQ{q:02d}", "type": kind, "system": system, "gold_items": gold_n,
                          "items_given": len(items), "correct": sum(flags),
                          "precision": round(p, 3), "recall": round(r, 3), "f1": round(f, 3)})
            for it, ok in zip(items, flags):
                detail.append({"CQ": f"CQ{q:02d}", "system": system, "item": it, "correct": ok})

    summary = []
    for system in ("RAG only", "KG + RAG"):
        rows = [r for r in per_q if r["system"] == system]
        summary.append({"system": system, "questions": len(rows),
                        "macro_precision": round(sum(r["precision"] for r in rows) / len(rows), 3),
                        "macro_recall": round(sum(r["recall"] for r in rows) / len(rows), 3),
                        "macro_f1": round(sum(r["f1"] for r in rows) / len(rows), 3)})

    def write_csv(name, rows):
        with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    write_csv("metrics_part1_labels.csv", part1)
    write_csv("metrics_part2_per_question.csv", per_q)
    write_csv("metrics_part2_summary.csv", summary)
    write_csv("metrics_part2_items.csv", detail)
    json.dump({"part1": part1, "per_question": per_q, "summary": summary},
              open(OUT / "metrics_results.json", "w"), indent=1)

    print("PART 1 - labels")
    for r in part1: print(r)
    print("\nPART 2 - per question")
    for r in per_q: print(r)
    print("\nPART 2 - macro average")
    for r in summary: print(r)


if __name__ == "__main__":
    main()
