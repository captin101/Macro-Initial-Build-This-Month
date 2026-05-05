"""
Agent C (Opus) - Dashboard Generator
Creates interactive HTML dashboard from categorized project data
"""

import json
from datetime import datetime
from typing import Dict, Any


def generate_html_dashboard(categorized_data: Dict[str, Any]) -> str:
    """Generate interactive HTML dashboard"""

    bucket_summary = categorized_data.get("bucket_summary", {})

    # Calculate totals and percentages
    total_projects = sum(b.get("count", 0) for b in bucket_summary.values())

    # Define 14 key milestone buckets with colors and descriptions
    buckets = [
        ("01_Awaiting_Power", "Awaiting Power", "#ef4444", "Waiting on power delivery"),
        ("02_Power_Delivered", "Power Delivered", "#f97316", "Power delivered to site"),
        ("03_Telco_Ready", "Telco Ready", "#fbbf24", "Telco ready for deployment"),
        ("04_RTC_Pending", "RTC Pending", "#eab308", "Real estate completed, RTC pending"),
        ("05_RTC_Ready", "RTC Ready", "#84cc16", "Ready to start construction"),
        ("06_Construction_Pending", "Construction Pending", "#a3e635", "Awaiting construction start"),
        ("07_In_Construction", "In Construction", "#06b6d4", "Building underway"),
        ("08_Construction_Complete", "Construction Complete", "#0ea5e9", "Building finished"),
        ("09_Transport_Active", "Transport Active", "#3b82f6", "Transport in progress"),
        ("10_Transport_Complete", "Transport Complete", "#1e40af", "Transport completed"),
        ("11_QC", "QC Phase", "#8b5cf6", "Quality checks underway"),
        ("12_QC_Integration", "QC & Integration", "#d946ef", "QC with system integration"),
        ("13_Operations_Live", "Operations Live", "#10b981", "Operations with network assurance"),
        ("14_Inservice", "Inservice", "#059669", "Activated for service"),
    ]

    # Build bucket rows (dynamically from data)
    bucket_rows = ""
    for bucket_id, bucket_name, color, description in buckets:
        bucket_data = bucket_summary.get(bucket_id, {})
        count = bucket_data.get("count", 0)
        projects = bucket_data.get("projects", [])
        percentage = (count / total_projects * 100) if total_projects > 0 else 0

        project_list = ""
        for p in projects[:5]:
            site_name = p.get("site_name", "Unknown")
            fuze_id = p.get("fuze_id", "")
            region = p.get("region", "")
            project_list += f'<li>{site_name} ({region}) - {fuze_id}</li>'

        if len(projects) > 5:
            project_list += f'<li><em>... and {len(projects) - 5} more</em></li>'

        bucket_rows += f"""
        <div class="bucket-card" style="border-left-color: {color}">
            <div class="bucket-header">
                <h3>{bucket_name}</h3>
                <span class="count-badge" style="background-color: {color}">{count}</span>
            </div>
            <p class="description">{description}</p>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {percentage}%; background-color: {color}"></div>
            </div>
            <p class="percentage">{percentage:.1f}% of portfolio</p>
            {f'<details><summary>View projects ({len(projects)})</summary><ul>{project_list}</ul></details>' if projects else '<p style="color: #999;">No projects</p>'}
        </div>
        """

    # Build timeline (only show buckets with projects for clarity)
    timeline_items = ""
    for bucket_id, bucket_name, color, description in buckets:
        bucket_data = bucket_summary.get(bucket_id, {})
        count = bucket_data.get("count", 0)
        if count > 0 or bucket_id in bucket_summary:  # Show if has projects or exists in data
            timeline_items += f"""
        <div class="timeline-item" style="background-color: {color}">
            <div class="timeline-count">{count}</div>
            <div class="timeline-label">{bucket_name.replace('_', ' ')}</div>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Macro New Build - Project Milestone Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        header {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }}

        h1 {{
            color: #1f2937;
            margin-bottom: 10px;
            font-size: 2.5em;
        }}

        .header-meta {{
            display: flex;
            gap: 30px;
            color: #6b7280;
            font-size: 0.95em;
        }}

        .meta-item {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .meta-value {{
            font-weight: bold;
            color: #1f2937;
        }}

        .timeline {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            overflow-x: auto;
        }}

        .timeline-container {{
            display: flex;
            gap: 12px;
            min-width: min-content;
            align-items: center;
            justify-content: space-between;
        }}

        .timeline-item {{
            flex: 1;
            min-width: 120px;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
            color: white;
            font-weight: bold;
            transition: transform 0.2s;
        }}

        .timeline-item:hover {{
            transform: scale(1.05);
        }}

        .timeline-count {{
            font-size: 1.8em;
            margin-bottom: 5px;
        }}

        .timeline-label {{
            font-size: 0.85em;
            opacity: 0.9;
        }}

        .buckets {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .bucket-card {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            border-left: 5px solid;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
        }}

        .bucket-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.15);
        }}

        .bucket-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }}

        .bucket-header h3 {{
            color: #1f2937;
            font-size: 1.2em;
        }}

        .count-badge {{
            color: white;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 1.1em;
            font-weight: bold;
        }}

        .description {{
            color: #6b7280;
            font-size: 0.9em;
            margin-bottom: 15px;
        }}

        .progress-bar {{
            background: #e5e7eb;
            height: 8px;
            border-radius: 4px;
            overflow: hidden;
            margin-bottom: 8px;
        }}

        .progress-fill {{
            height: 100%;
            border-radius: 4px;
            transition: width 0.3s ease;
        }}

        .percentage {{
            color: #9ca3af;
            font-size: 0.85em;
            margin-bottom: 15px;
        }}

        details {{
            cursor: pointer;
        }}

        summary {{
            color: #667eea;
            font-weight: 600;
            margin-bottom: 10px;
            user-select: none;
        }}

        summary:hover {{
            color: #764ba2;
        }}

        ul {{
            list-style: none;
            margin-left: 0;
        }}

        li {{
            padding: 8px 0;
            color: #4b5563;
            font-size: 0.9em;
            border-bottom: 1px solid #f0f0f0;
        }}

        li:last-child {{
            border-bottom: none;
        }}

        li em {{
            color: #9ca3af;
            font-style: italic;
        }}

        .stats {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
        }}

        .stat-item {{
            padding: 15px;
            background: #f9fafb;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}

        .stat-label {{
            color: #6b7280;
            font-size: 0.85em;
            margin-bottom: 8px;
        }}

        .stat-value {{
            color: #1f2937;
            font-size: 2em;
            font-weight: bold;
        }}

        footer {{
            text-align: center;
            color: white;
            padding: 20px;
            font-size: 0.85em;
            opacity: 0.8;
        }}

        @media (max-width: 768px) {{
            h1 {{
                font-size: 1.8em;
            }}

            .header-meta {{
                flex-direction: column;
                gap: 15px;
            }}

            .buckets {{
                grid-template-columns: 1fr;
            }}

            .timeline-container {{
                flex-wrap: wrap;
            }}

            .timeline-item {{
                min-width: 100px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Macro New Build - Project Milestone Dashboard</h1>
            <div class="header-meta">
                <div class="meta-item">
                    <span>Portfolio:</span>
                    <span class="meta-value">Macro New Build</span>
                </div>
                <div class="meta-item">
                    <span>Total Projects:</span>
                    <span class="meta-value">{total_projects}</span>
                </div>
                <div class="meta-item">
                    <span>Generated:</span>
                    <span class="meta-value">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
                </div>
            </div>
        </header>

        <div class="timeline">
            <div class="timeline-container">
                {timeline_items}
            </div>
        </div>

        <div class="buckets">
            {bucket_rows}
        </div>

        <div class="stats">
            <div class="stat-item">
                <div class="stat-label">In Execution (Build + Transport)</div>
                <div class="stat-value">{sum([bucket_summary.get(b, {}).get("count", 0) for b in ["07_In_Construction", "08_Construction_Complete", "09_Transport_Active", "10_Transport_Complete"]])}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">In Final Stages (QC)</div>
                <div class="stat-value">{sum([bucket_summary.get(b, {}).get("count", 0) for b in ["11_QC", "12_QC_Integration"]])}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Live (Ops + Inservice)</div>
                <div class="stat-value">{sum([bucket_summary.get(b, {}).get("count", 0) for b in ["13_Operations_Live", "14_Inservice"]])}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Pre-Execution</div>
                <div class="stat-value">{sum([bucket_summary.get(b, {}).get("count", 0) for b in ["01_Awaiting_Power", "02_Power_Delivered", "03_Telco_Ready", "04_RTC_Pending", "05_RTC_Ready", "06_Construction_Pending"]])}</div>
            </div>
        </div>

        <footer>
            <p>Macro New Build Project Milestone Tracker | Generated by 3-Agent Pipeline</p>
        </footer>
    </div>
</body>
</html>
"""
    return html


def generate_dashboard(categorized_data: Dict[str, Any], output_path: str) -> str:
    """Generate and save HTML dashboard"""
    html_content = generate_html_dashboard(categorized_data)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    return output_path


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python agent_c_dashboard.py <categorized_json> <output_html>")
        sys.exit(1)

    with open(sys.argv[1], 'r') as f:
        data = json.load(f)

    output_file = generate_dashboard(data, sys.argv[2])
    print(f"Dashboard generated: {output_file}")
