"""
Agent A (Haiku) - CSV Data Importer
Imports real Macro New Build CSV and normalizes milestone data
"""

import csv
import json
from datetime import datetime
from typing import List, Dict, Any

def load_csv(filepath: str) -> List[Dict[str, Any]]:
    """Load CSV file and return as list of dictionaries"""
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv.DictReader(f)
        return list(reader)

def normalize_date(date_str: str) -> str:
    """Normalize date string or return None"""
    if not date_str or date_str.strip().lower() in ['', 'null', 'none', 'n/a', '01/01/1900']:
        return None
    date_str = date_str.strip()
    try:
        # Try MM/DD/YYYY format (common in your data)
        if '/' in date_str:
            parts = date_str.split('/')
            if len(parts) == 3:
                m, d, y = parts
                return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
        # Try ISO format
        parsed = datetime.fromisoformat(date_str)
        return parsed.isoformat().split('T')[0]
    except (ValueError, AttributeError):
        return None

def has_date(value: str) -> bool:
    """Check if field has a valid date value"""
    return normalize_date(value) is not None

def map_to_project_record(row: Dict[str, str]) -> Dict[str, Any]:
    """Map CSV row to standardized project record"""
    return {
        "site_name": row.get("Site Name", "").strip(),
        "fuze_project_id": row.get("FUZE Project ID", "").strip(),
        "project_milestone_status": row.get("Project Milestone Status (CTX)", "").strip(),
        "sub_region": row.get("Sub Region", "").strip(),

        # Key milestone dates (A = actual, F = forecast)
        "power_delivered_a": normalize_date(row.get("Power Delivered (A)", "")),
        "power_delivered_f": normalize_date(row.get("Power Delivered (F)", "")),
        "telco_ready_a": normalize_date(row.get("Telco Ready (A)", "")),
        "telco_ready_f": normalize_date(row.get("Telco Ready (F)", "")),
        "cable_placed_a": normalize_date(row.get("Cable Placed (A)", "")),
        "cable_placed_f": normalize_date(row.get("Cable Placed (F)", "")),
        "construction_started_a": normalize_date(row.get("Construction Started (A)", "")),
        "construction_started_f": normalize_date(row.get("Construction Started (F)", "")),
        "physical_construction_completed_a": normalize_date(row.get("Physical Construction Completed (A)", "")),
        "physical_construction_completed_f": normalize_date(row.get("Physical Construction Completed (F)", "")),
        "transport_completed_a": normalize_date(row.get("Transport Completed (A)", "")),
        "transport_completed_f": normalize_date(row.get("Transport Completed (F)", "")),
        "quality_check_complete": normalize_date(row.get("Quality Check Complete", "")),
        "integration_completed_a": normalize_date(row.get("Integration Completed (A)", "")),
        "inservice_activation_a": normalize_date(row.get("Inservice Activation (A)", "")),

        # Status fields
        "site_status": row.get("Site Status", "").strip(),
        "transport_vendor": row.get("Transport Vendor", "").strip(),
        "construction_awarded_a": normalize_date(row.get("Construction Awarded (A)", "")),
        "transport_awarded_a": normalize_date(row.get("Transport Awarded (A)", "")),

        # For vendor type inference (if available)
        "gc_vendor_1": row.get("GC Vendor 1", "").strip(),

        "imported_at": datetime.now().isoformat()
    }

def import_and_normalize(csv_filepath: str) -> Dict[str, Any]:
    """Main import function"""
    raw_data = load_csv(csv_filepath)

    normalized_projects = [map_to_project_record(row) for row in raw_data]

    summary = {
        "total_projects": len(normalized_projects),
        "import_timestamp": datetime.now().isoformat(),
        "projects": normalized_projects
    }

    return summary

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python agent_a_csv_importer.py <csv_filepath>")
        sys.exit(1)

    csv_file = sys.argv[1]
    result = import_and_normalize(csv_file)

    print(json.dumps(result, indent=2))
