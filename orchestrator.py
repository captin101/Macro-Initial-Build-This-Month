"""
Main Orchestrator - Runs 3-Agent Pipeline
Agent A (Haiku) -> Agent B (Opus) -> Agent C (Dashboard)
"""

import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from agent_a_csv_importer import import_and_normalize
from agent_b_categorizer import analyze_projects
from agent_c_dashboard import generate_dashboard


class ProjectMilestoneOrchestrator:
    """Orchestrates the 3-agent pipeline"""

    def __init__(self, csv_filepath: str):
        self.csv_filepath = csv_filepath
        self.normalized_data = None
        self.categorized_data = None
        self.output_dir = Path(__file__).parent / "output"
        self.output_dir.mkdir(exist_ok=True)

    def run_agent_a(self):
        """Agent A: Import and normalize CSV data"""
        print("[Agent A] Starting CSV import...")
        self.normalized_data = import_and_normalize(self.csv_filepath)
        count = self.normalized_data['total_projects']
        print(f"[Agent A] OK - Imported {count} projects")
        return self.normalized_data

    def run_agent_b(self):
        """Agent B: Categorize projects into milestone buckets"""
        if not self.normalized_data:
            print("[Agent B] ERROR: No normalized data from Agent A")
            return None

        print("[Agent B] Starting project categorization...")
        self.categorized_data = analyze_projects(self.normalized_data)
        print("[Agent B] OK - Projects categorized into 8 milestone buckets")

        # Print summary to console
        self._print_bucket_summary()
        return self.categorized_data

    def run_agent_c(self):
        """Agent C: Generate interactive HTML dashboard"""
        if not self.categorized_data:
            print("[Agent C] ERROR: No categorized data from Agent B")
            return None

        print("[Agent C] Generating interactive HTML dashboard...")

        # Generate HTML dashboard file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dashboard_file = self.output_dir / f"dashboard_{timestamp}.html"
        generate_dashboard(self.categorized_data, str(dashboard_file))

        print("[Agent C] OK - Dashboard ready")
        return str(dashboard_file)

    def _print_bucket_summary(self):
        """Print summary table to console"""
        print("\n" + "="*80)
        print("PROJECT MILESTONE BUCKET SUMMARY - MACRO NEW BUILD".center(80))
        print("="*80)

        summary = self.categorized_data.get("bucket_summary", {})
        blocker_summary = self.categorized_data.get("blocker_summary", {})
        total = 0

        print(f"{'Bucket':<35} {'Count':>10}")
        print("-"*80)

        buckets_order = [
            "INS_A",
            "Telco_Ready_A",
            "Cable_Placed_A",
            "RTC_Pending",
            "Construction",
            "Transport",
            "QC_Integration",
            "Complete"
        ]

        for bucket in buckets_order:
            if bucket not in summary:
                continue

            data = summary[bucket]
            count = data["count"]
            total += count
            print(f"{bucket:<35} {count:>10}")

        print("-"*80)
        print(f"{'TOTAL':<35} {total:>10}")
        print("="*80)

        # Print blockers
        if blocker_summary and any(blocker_summary.values()):
            print("\n[!] CRITICAL BLOCKERS:")
            print("-"*80)
            for blocker_type, count in sorted(blocker_summary.items(), key=lambda x: x[1], reverse=True):
                if count > 0:
                    print(f"{blocker_type:<35} {count:>3} projects")
            print("="*80)

    def save_outputs(self):
        """Save all output files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save normalized data
        normalized_file = self.output_dir / f"agent_a_normalized_{timestamp}.json"
        with open(normalized_file, 'w') as f:
            json.dump(self.normalized_data, f, indent=2)
        print(f"\n[OUT] Agent A: {normalized_file}")

        # Save categorized data
        categorized_file = self.output_dir / f"agent_b_categorized_{timestamp}.json"
        with open(categorized_file, 'w') as f:
            json.dump(self.categorized_data, f, indent=2)
        print(f"[OUT] Agent B: {categorized_file}")

        # Agent C output is already generated
        dashboard_file = self.output_dir / f"dashboard_{timestamp}.html"
        if dashboard_file.exists():
            print(f"[OUT] Agent C (HTML): {dashboard_file}")

        # Save summary report
        report_file = self.output_dir / f"PLAN_OF_RECORD_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(self._generate_report())
        print(f"[OUT] Plan of Record: {report_file}")

        return {
            "normalized": str(normalized_file),
            "categorized": str(categorized_file),
            "dashboard": str(dashboard_file),
            "report": str(report_file)
        }

    def _generate_report(self) -> str:
        """Generate Plan of Record report"""
        summary = self.categorized_data.get("bucket_summary", {})
        blockers = self.categorized_data.get("blockers", {})
        blocker_summary = self.categorized_data.get("blocker_summary", {})

        report = f"""
PROJECT MILESTONE TRACKING - PLAN OF RECORD
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Portfolio: Macro New Build

Total Projects Analyzed: {self.normalized_data.get('total_projects', 0)}

BUCKET DISTRIBUTION:
────────────────────────────────────────────────────────────────

"""

        buckets_order = [
            ("INS_A", "Awaiting Power Delivery"),
            ("Telco_Ready_A", "Power Delivered - Telco Ready"),
            ("Cable_Placed_A", "Cable Placed"),
            ("RTC_Pending", "Ready to Construct"),
            ("Construction", "In Construction"),
            ("Transport", "In Transport"),
            ("QC_Integration", "QC & Integration"),
            ("Complete", "Complete - Live")
        ]

        for bucket_id, bucket_name in buckets_order:
            if bucket_id in summary:
                data = summary[bucket_id]
                count = data["count"]
                report += f"  {bucket_name:<35} {count:>4} projects\n"

        report += f"""

BLOCKERS (Projects Not Progressing):
────────────────────────────────────────────────────────────────

"""

        for blocker_type, count in sorted(blocker_summary.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                if blocker_type in blockers:
                    projects_list = ', '.join(blockers[blocker_type][:5])
                    if len(blockers[blocker_type]) > 5:
                        projects_list += f"... +{len(blockers[blocker_type])-5} more"
                    report += f"\n[{blocker_type}] ({count} projects)\n"
                    report += f"  Projects: {projects_list}\n"

        report += f"""

RECOMMENDATIONS:
────────────────────────────────────────────────────────────────

1. Focus on highest-count blockers first
2. Coordinate with field teams on construction starts
3. Monitor power delivery progress
4. Track transport milestone completions

────────────────────────────────────────────────────────────────
End of Report
"""

        return report

    def run_full_pipeline(self):
        """Execute complete 3-agent pipeline"""
        print("\n>>> STARTING MACRO NEW BUILD PROJECT MILESTONE PIPELINE\n")

        try:
            # Run all three agents
            self.run_agent_a()
            self.run_agent_b()
            self.run_agent_c()

            # Save outputs
            outputs = self.save_outputs()

            print("\n[OK] PIPELINE COMPLETE")
            print("\nNext Steps:")
            print("1. Check outputs in output/ directory")
            print("2. Review PLAN_OF_RECORD_*.txt for talking points")
            print("3. Use agent_b_categorized_*.json for detailed analysis")

            return outputs

        except Exception as e:
            print(f"\n[ERROR] Pipeline Error: {e}")
            import traceback
            traceback.print_exc()
            raise


def main():
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <csv_filepath>")
        print("\nExample:")
        print("  python orchestrator.py RangelCTXNewBuildsthismonth1777918610090.csv")
        sys.exit(1)

    csv_file = sys.argv[1]

    if not Path(csv_file).exists():
        print(f"ERROR: CSV file not found: {csv_file}")
        sys.exit(1)

    orchestrator = ProjectMilestoneOrchestrator(csv_file)
    orchestrator.run_full_pipeline()


if __name__ == "__main__":
    main()
