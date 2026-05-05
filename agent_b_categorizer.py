"""
Agent B (Opus) - Project Categorization & Bucket Assignment
Creates 18+ granular milestone buckets based on Project Milestone Status (CTX)
and detailed milestone date tracking (A) (F) combinations
"""

import json
from datetime import datetime
from typing import List, Dict, Any

class MilestoneBucketAnalyzer:
    """Determines project milestone bucket using CTX status and (A)/(F) milestones"""

    # 14 Key milestone buckets for executive visibility
    BUCKETS = [
        "01_Awaiting_Power",
        "02_Power_Delivered",
        "03_Telco_Ready",
        "04_RTC_Pending",
        "05_RTC_Ready",
        "06_Construction_Pending",
        "07_In_Construction",
        "08_Construction_Complete",
        "09_Transport_Active",
        "10_Transport_Complete",
        "11_QC",
        "12_QC_Integration",
        "13_Operations_Live",
        "14_Inservice"
    ]

    def __init__(self):
        self.blockers = {
            "power_delivery": [],
            "telco_ready": [],
            "cable_placed": [],
            "construction_start": [],
            "construction_complete": [],
            "transport_complete": [],
            "integration": [],
            "inservice": []
        }

    def has_date(self, value: str) -> bool:
        """Check if value is a valid date"""
        return value and value.strip() and value.strip().lower() not in ['', 'null', 'none', 'n/a', '01/01/1900']

    def determine_bucket(self, project: Dict[str, Any]) -> tuple:
        """
        Determine bucket using 14 key milestone stages.
        Uses Project Milestone Status (CTX) as primary indicator.
        Returns: (bucket_name, reasoning)
        """
        status = project.get("project_milestone_status", "").strip()

        # Get all key date fields
        power_a = self.has_date(project.get("power_delivered_a", ""))
        telco_a = self.has_date(project.get("telco_ready_a", ""))
        rtc_finalized = self.has_date(project.get("rtc_milestone_finalized", ""))
        const_start_a = self.has_date(project.get("construction_started_a", ""))
        const_end_a = self.has_date(project.get("physical_construction_completed_a", ""))
        transport_a = self.has_date(project.get("transport_completed_a", ""))
        integration_a = self.has_date(project.get("integration_completed_a", ""))
        qa_a = self.has_date(project.get("quality_check_complete", ""))
        cq_status = project.get("conquest_cq_milestone_status", "").strip()
        inservice_a = self.has_date(project.get("inservice_activation_a", ""))

        # PRIMARY: Use Project Milestone Status (CTX) for direct mapping
        # Check most specific statuses first
        if status:
            if "Inservice" in status or "Activation" in status:
                return "14_Inservice", f"Status: {status}"
            elif "OPs" in status:
                return "13_Operations_Live", f"Status: {status}"
            elif "QC + Integration" in status:
                return "12_QC_Integration", f"Status: {status}"
            elif "QC" in status:
                return "11_QC", f"Status: {status}"
            elif "Cmplt - Pending" in status:  # Construction Complete - Pending Transport
                return "10_Transport_Complete", f"Status: {status}"
            elif "Cnstr and Trnsp" in status:  # Construction AND Transport happening together
                return "09_Transport_Active", f"Status: {status}"
            elif "Re-Trip" in status:  # Re-Trip for transport
                return "09_Transport_Active", f"Status: {status}"
            elif "Cnstr" in status or "Construction" in status:  # Pure construction
                return "07_In_Construction", f"Status: {status}"
            elif "Trnsp" in status or "Transport" in status:
                return "09_Transport_Active", f"Status: {status}"

        # SECONDARY: Use detailed (A) dates for projects without clear CTX status

        # Final milestone - Inservice Activation (A) populated
        if inservice_a:
            return "14_Inservice", "Inservice Activation (A) populated"

        # 2nd to last milestone - Operations
        if "OPs" in status:
            return "13_Operations_Live", "Operations with network assurance"

        # QC/Integration phases
        if integration_a or (cq_status and cq_status not in ["INACTIVE", ""]):
            if "QC" in status or qa_a:
                return "12_QC_Integration", "QC with Integration"
            return "12_QC_Integration", "Integration phase"

        if qa_a or (cq_status and cq_status not in ["INACTIVE", ""]):
            return "11_QC", "QC phase"

        # Transport phases
        if transport_a:
            return "10_Transport_Complete", "Transport completed"

        if const_end_a and not transport_a:
            return "09_Transport_Active", "Transport in progress"

        # Construction phases
        if const_end_a:
            return "08_Construction_Complete", "Construction completed"

        if const_start_a and not const_end_a:
            return "07_In_Construction", "Construction in progress"

        if rtc_finalized and not const_start_a:
            return "06_Construction_Pending", "Ready for construction"

        # RTC phases
        if rtc_finalized:
            return "05_RTC_Ready", "RTC milestone finalized"

        if telco_a and not rtc_finalized:
            return "04_RTC_Pending", "Telco ready, RTC pending"

        # Telco phase
        if telco_a:
            return "03_Telco_Ready", "Telco ready"

        # Power phases
        if power_a:
            return "02_Power_Delivered", "Power delivered"

        # Initial - no power
        return "01_Awaiting_Power", "Awaiting power delivery"

    def categorize_projects(self, projects: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Categorize all projects into milestone buckets"""
        bucket_projects = {bucket: [] for bucket in self.BUCKETS}

        for project in projects:
            bucket, reasoning = self.determine_bucket(project)

            site_name = project.get("site_name", f"Project_{project.get('fuze_project_id', '')}")
            project_entry = {
                "site_name": site_name,
                "fuze_id": project.get("fuze_project_id", ""),
                "status": project.get("project_milestone_status", ""),
                "region": project.get("sub_region", ""),
                "bucket_reasoning": reasoning
            }

            if bucket in bucket_projects:
                bucket_projects[bucket].append(project_entry)
            else:
                bucket_projects[bucket] = [project_entry]

        # Build summary
        summary = {
            "analysis_timestamp": datetime.now().isoformat(),
            "total_projects_analyzed": len(projects),
            "bucket_summary": {},
            "blockers": self.blockers,
            "blocker_summary": {k: len(v) for k, v in self.blockers.items()}
        }

        # Add all buckets (only non-empty ones for clarity)
        for bucket in sorted(bucket_projects.keys()):
            projects_list = bucket_projects[bucket]
            if projects_list or bucket in self.BUCKETS:  # Show empty buckets too
                summary["bucket_summary"][bucket] = {
                    "count": len(projects_list),
                    "projects": projects_list
                }

        return summary


def analyze_projects(normalized_data: Dict[str, Any]) -> Dict[str, Any]:
    """Main analysis function"""
    analyzer = MilestoneBucketAnalyzer()
    return analyzer.categorize_projects(normalized_data.get("projects", []))


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python agent_b_categorizer.py <normalized_json_file>")
        sys.exit(1)

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        data = json.load(f)

    result = analyze_projects(data)
    print(json.dumps(result, indent=2))
