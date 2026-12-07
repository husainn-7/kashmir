
import json
import hashlib
import re
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "raw" / "fawaz" / "editions"
OUTPUT = ROOT / "logs" / "integrity_audit.json"

COLLECTIONS = {
    "bukhari": "Sahih al-Bukhari",
    "muslim": "Sahih Muslim",
    "abudawud": "Sunan Abi Dawud",
    "tirmidhi": "Jami' at-Tirmidhi",
    "nasai": "Sunan an-Nasa'i",
    "ibnmajah": "Sunan Ibn Majah",
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":")
    )


def audit_file(path):
    raw = path.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    records = data["hadiths"]

    if not isinstance(records, list):
        raise ValueError("Hadith records must be a list")

    issues = []
    identifiers = Counter()
    texts = Counter()
    grades = Counter()
    books = Counter()
    record_manifest = []
    empty_grades = 0

    for index, record in enumerate(records):

        if not isinstance(record, dict):
            issues.append({
                "index": index,
                "issue": "Invalid record structure"
            })
            continue

        number = record.get("hadithnumber")
        arabic_number = record.get("arabicnumber")
        text = record.get("text")
        reference = record.get("reference")
        grading = record.get("grades")

        if number is None:
            issues.append({
                "index": index,
                "issue": "Missing hadithnumber"
            })
        else:
            identifiers[canonical(number)] += 1

        if arabic_number is None:
            issues.append({
                "index": index,
                "issue": "Missing arabicnumber"
            })

        if not isinstance(text, str) or not text.strip():
            issues.append({
                "index": index,
                "number": number,
                "issue": "Empty or invalid narration text"
            })
            text_hash = None
        else:
            text_hash = sha256(text.encode("utf-8"))
            texts[text_hash] += 1

            if "\ufffd" in text:
                issues.append({
                    "index": index,
                    "number": number,
                    "issue": "Unicode replacement character"
                })

        if not isinstance(reference, dict):
            issues.append({
                "index": index,
                "number": number,
                "issue": "Missing or invalid reference"
            })
        else:
            book = reference.get("book")
            hadith = reference.get("hadith")

            if book is None or hadith is None:
                issues.append({
                    "index": index,
                    "number": number,
                    "issue": "Incomplete reference"
                })

            if book is not None:
                books[canonical(book)] += 1

        if grading is None or grading == []:
            empty_grades += 1

        elif not isinstance(grading, list):
            issues.append({
                "index": index,
                "number": number,
                "issue": "Unexpected grading structure"
            })

        else:
            for grade in grading:
                grades[canonical(grade)] += 1

        record_manifest.append({
            "index": index,
            "hadithnumber": number,
            "arabicnumber": arabic_number,
            "reference": reference,
            "text_sha256": text_hash,
            "record_sha256": sha256(
                canonical(record).encode("utf-8")
            )
        })

    duplicate_ids = {
        key: count
        for key, count in identifiers.items()
        if count > 1
    }

    repeated_texts = sum(
        count - 1
        for count in texts.values()
        if count > 1
    )

    return {
        "file": path.relative_to(ROOT).as_posix(),
        "file_sha256": sha256(raw),
        "file_size_bytes": len(raw),
        "metadata": data.get("metadata"),
        "total_records": len(records),
        "unique_identifiers": len(identifiers),
        "duplicate_identifiers": duplicate_ids,
        "repeated_exact_texts": repeated_texts,
        "records_without_explicit_grades": empty_grades,
        "grading_inventory": dict(grades),
        "book_inventory": dict(books),
        "structural_issues": issues,
        "record_manifest": record_manifest,
        "verification_status": "UNVERIFIED"
    }


def main():
    print("=" * 72)
    print("KASHMIR - SOURCE INTEGRITY AUDITOR v0.1.0")
    print("=" * 72)

    if not SOURCE.is_dir():
        raise SystemExit("ERROR: Source directory not found")

    report = {
        "system": "KASHMIR",
        "audit_version": "0.1.0",
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "source": "Fawaz Hadith API",
        "files": [],
        "errors": [],
        "release_status": "BLOCKED",
        "independently_verified_records": 0
    }

    total_records = 0
    arabic_records = 0
    issue_count = 0

    pattern = re.compile(
        r"^[a-z]{3}-"
        r"(bukhari|muslim|abudawud|"
        r"tirmidhi|nasai|ibnmajah)\d*\.json$"
    )

    files = sorted(
        path for path in SOURCE.glob("*.json")
        if pattern.fullmatch(path.name)
    )

    expected = {
        f"ara-{collection}.json"
        for collection in COLLECTIONS
    }

    found = {path.name for path in files}
    missing = sorted(expected - found)

    report["missing_primary_arabic_files"] = missing

    for path in files:
        try:
            result = audit_file(path)
            report["files"].append(result)

            count = result["total_records"]
            issues = len(result["structural_issues"])

            total_records += count
            issue_count += issues

            if path.name in expected:
                arabic_records += count

            print(
                f"{path.stem:<22} "
                f"Records: {count:>6} | "
                f"Issues: {issues:>5} | "
                f"Duplicate IDs: "
                f"{len(result['duplicate_identifiers'])}"
            )

        except Exception as exc:
            report["errors"].append({
                "file": path.name,
                "error": str(exc)
            })
            print(f"ERROR: {path.name}: {exc}")

    report["summary"] = {
        "files_discovered": len(files),
        "files_audited": len(report["files"]),
        "total_language_and_variant_records": total_records,
        "primary_arabic_records": arabic_records,
        "structural_issues": issue_count,
        "file_errors": len(report["errors"])
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("-" * 72)
    print(f"Files discovered: {len(files)}")
    print(f"Files audited: {len(report['files'])}")
    print(f"Primary Arabic records: {arabic_records:,}")
    print(f"All language/variant records: {total_records:,}")
    print(f"Structural issues: {issue_count}")
    print(f"File errors: {len(report['errors'])}")
    print(f"Missing Arabic files: {missing}")
    print("Independently verified records: 0")
    print("Production release: BLOCKED")
    print(f"Audit saved to: {OUTPUT}")
    print("=" * 72)

    if missing or report["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
