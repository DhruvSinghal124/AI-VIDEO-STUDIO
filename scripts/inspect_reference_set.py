"""Batch-inspect VIDEO_01.mp4 ... VIDEO_12.mp4 in a private references folder."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from studio.media import MediaToolError, make_contact_sheet, probe_media


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="references", help="Private reference directory")
    parser.add_argument("--output", default="work/reference_intake")
    parser.add_argument("--frames", type=int, default=16)
    args = parser.parse_args()

    source_dir = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    inventory = []
    for index in range(1, 13):
        filename = f"VIDEO_{index:02d}.mp4"
        source = source_dir / filename
        if not source.exists():
            inventory.append({"id": index, "filename": filename, "status": "MISSING"})
            print(f"[MISSING] {source}")
            continue
        try:
            metadata = probe_media(source)
            contact = output_dir / f"VIDEO_{index:02d}_contact_sheet.jpg"
            make_contact_sheet(source, contact, count=args.frames)
            inventory.append({
                "id": index,
                "filename": filename,
                "status": "METADATA_AND_CONTACT_SHEET_CREATED",
                "metadata": metadata,
                "contact_sheet": str(contact),
                "audio_review": "PENDING HUMAN LISTENING",
                "visual_review": "PENDING HUMAN REVIEW OF CONTACT SHEET AND FULL VIDEO",
            })
            print(f"[OK] {filename}: {metadata['duration_seconds']:.2f}s")
        except (MediaToolError, FileNotFoundError, OSError, ValueError) as exc:  # record per-file failures
            inventory.append({"id": index, "filename": filename, "status": "ERROR", "error": str(exc)})
            print(f"[ERROR] {filename}: {exc}")

    report = output_dir / "reference_intake.json"
    report.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {report}")


if __name__ == "__main__":
    main()
