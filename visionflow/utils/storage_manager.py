from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def flatten_dict(data: dict[str, Any], parent_key: str = "", sep: str = ".") -> dict[str, Any]:
    """Recursively flatten a nested dictionary using dot-separated keys."""
    flat: dict[str, Any] = {}
    for key, value in data.items():
        new_key = f"{parent_key}{sep}{key}" if parent_key else key
        if isinstance(value, dict):
            flat.update(flatten_dict(value, parent_key=new_key, sep=sep))
        else:
            flat[new_key] = value
    return flat


class StorageManager:
    """Manages date-partitioned (YYYY/MM/DD) output directories and JSON/CSV reports."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir

    def __repr__(self) -> str:
        return f"StorageManager(base_dir={self.base_dir!r})"

    def get_date_dir(self, dt: datetime | None = None) -> Path:
        """Create and return the YYYY/MM/DD directory for the given date (defaults to UTC today)."""
        target = dt or datetime.now(timezone.utc)
        date_dir = self.base_dir / f"{target.year:04d}" / f"{target.month:02d}" / f"{target.day:02d}"
        date_dir.mkdir(parents=True, exist_ok=True)
        return date_dir

    def save_json_report(self, job_id: str, payload: dict[str, Any], dt: datetime | None = None) -> Path:
        """Save the raw structured report as a formatted JSON file."""
        output_path = self.get_date_dir(dt) / f"{job_id}_report.json"
        with output_path.open("w", encoding="utf-8") as outfile:
            json.dump(payload, outfile, indent=2)
        return output_path

    def save_csv_report(
        self,
        job_id: str,
        records: list[dict[str, Any]],
        dt: datetime | None = None,
    ) -> Path:
        """Flatten nested detection records and export them to a CSV file."""
        if not records:
            raise ValueError("Cannot export CSV report: records list is empty.")

        flattened_rows = [flatten_dict(record) for record in records]
        fieldnames = list(dict.fromkeys(key for row in flattened_rows for key in row.keys()))

        output_path = self.get_date_dir(dt) / f"{job_id}_report.csv"
        with output_path.open("w", encoding="utf-8", newline="") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(flattened_rows)
        return output_path


if __name__ == "__main__":
    manager = StorageManager(Path("storage"))
    sample_job_id = "vf-101"
    sample_detections = [
        {
            "job_id": sample_job_id,
            "frame": 1,
            "detection": {"label": "car", "confidence": 0.95, "bbox": {"x": 120, "y": 80}},
        },
        {
            "job_id": sample_job_id,
            "frame": 2,
            "detection": {"label": "person", "confidence": 0.91, "bbox": {"x": 310, "y": 140}},
        },
    ]

    json_path = manager.save_json_report(sample_job_id, {"job_id": sample_job_id, "detections": sample_detections})
    csv_path = manager.save_csv_report(sample_job_id, sample_detections)

    print(f"Manager:    {manager}")
    print(f"JSON saved: {json_path}")
    print(f"CSV saved:  {csv_path}")