from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


APP_ALIASES = {
    "slack": "Slack",
    "google workspace": "Google Workspace",
    "unity pro": "Unity Pro",
    "adobe creative cloud": "Adobe Creative Cloud",
    "figma": "Figma",
    "github": "GitHub",
    "jira": "Jira",
    "linear": "Linear",
    "notion": "Notion",
    "1password": "1Password",
    "zoom": "Zoom",
    "perforce helix core": "Perforce Helix Core",
    "discord nitro": "Discord Nitro",
    "miro": "Miro",
    "aws": "AWS",
    "hubspot": "HubSpot",
}


CRITICALITY = {
    "Google Workspace": "High",
    "Slack": "Medium",
    "1Password": "Critical",
    "GitHub": "Critical",
    "AWS": "Critical",
    "Perforce Helix Core": "Critical",
    "Unity Pro": "High",
    "Notion": "High",
    "Jira": "High",
    "Linear": "Medium",
    "Adobe Creative Cloud": "Medium",
    "Figma": "Medium",
    "Zoom": "Medium",
    "HubSpot": "Medium",
    "Miro": "Low",
    "Discord Nitro": "Low",
}


def read_csv(path: Path) -> List[Dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        return [dict(row) for row in csv.DictReader(file)]


def write_csv(path: Path, rows: List[Dict[str, object]], fieldnames: List[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def clean_str(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def is_blank(value: object) -> bool:
    value = clean_str(value).lower()
    return value in {"", "n/a", "na", "none", "null"}


def normalize_app_name(app: object) -> str:
    key = clean_str(app).lower()
    return APP_ALIASES.get(key, clean_str(app))


def to_float(value: object) -> Optional[float]:
    if is_blank(value):
        return None
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def csv_money(value: Optional[float]) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    return f"{value:.2f}"


def md_money(value: float) -> str:
    return f"${value:,.2f}"


def parse_date(value: str) -> Optional[date]:
    if is_blank(value):
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def pick_primary_record(rows: List[Dict[str, object]]) -> Dict[str, object]:
    return sorted(
        rows,
        key=lambda row: (
            0 if is_blank(row.get("owner")) else 1,
            0 if is_blank(row.get("renewal_date")) else 1,
            to_float(row.get("monthly_cost_usd")) or 0,
        ),
        reverse=True,
    )[0]


def app_recommendation(app: str, sso: str, unused_seats: Optional[float], monthly_cost: float, duplicate_count: int) -> str:
    unused = unused_seats or 0

    if duplicate_count:
        return "Keep the primary subscription and cancel the duplicate after billing validation"

    if app == "AWS":
        return "Keep, but add owner review, tagging, budget alerts, and monthly cost reporting"

    if sso.lower() == "no" and CRITICALITY.get(app) in {"Critical", "High"}:
        return "Keep only with SSO/MFA remediation and a formal access review"

    if unused > 0 and monthly_cost >= 200:
        return "Renew only after right-sizing unused seats"

    if unused > 0:
        return "Keep, but reduce unused seats at the next renewal"

    return "Keep and review quarterly"


def md_table(rows: List[Dict[str, object]], columns: List[str]) -> str:
    if not rows:
        return "No rows found.\n"

    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"
    lines = [header, separator]

    for row in rows:
        values = [str(row.get(column, "")).replace("|", "/") for column in columns]
        lines.append("| " + " | ".join(values) + " |")

    return "\n".join(lines) + "\n"


def build_access_summary(access_rows: List[Dict[str, str]], employees_by_email: Dict[str, Dict[str, str]]):
    counts = defaultdict(
        lambda: {
            "actual_access_count": 0,
            "active_access_count": 0,
            "departed_access_count": 0,
        }
    )

    enriched_access = []
    seen = set()

    for row in access_rows:
        email = clean_str(row.get("email")).lower()
        app = normalize_app_name(row.get("app"))
        employee = employees_by_email.get(email, {})
        status = clean_str(employee.get("status", "unknown")).lower() or "unknown"

        key = (app, email)
        if key not in seen:
            seen.add(key)
            counts[app]["actual_access_count"] += 1

            if status == "active":
                counts[app]["active_access_count"] += 1
            elif status == "departed":
                counts[app]["departed_access_count"] += 1

        enriched_access.append(
            {
                "email": email,
                "name": clean_str(employee.get("name", "Unknown")),
                "department": clean_str(employee.get("department", "Unknown")),
                "status": status,
                "departure_date": clean_str(employee.get("departure_date", "")),
                "app": app,
            }
        )

    return counts, enriched_access


def main() -> None:
    saas_raw = read_csv(DATA_DIR / "saas-portfolio.csv")
    employees = read_csv(DATA_DIR / "employees.csv")
    access_raw = read_csv(DATA_DIR / "app-access.csv")

    employees_by_email = {clean_str(employee["email"]).lower(): employee for employee in employees}
    departed_employees = [
        employee for employee in employees if clean_str(employee.get("status")).lower() == "departed"
    ]

    access_counts, enriched_access = build_access_summary(access_raw, employees_by_email)

    saas_by_app = defaultdict(list)
    raw_monthly_spend = 0.0

    for row in saas_raw:
        app = normalize_app_name(row.get("app"))
        row["app_norm"] = app
        raw_monthly_spend += to_float(row.get("monthly_cost_usd")) or 0.0
        saas_by_app[app].append(row)

    clean_rows = []

    for app, records in sorted(saas_by_app.items()):
        primary = pick_primary_record(records)
        duplicates = [record for record in records if record is not primary]
        duplicate_monthly_cost = sum(to_float(record.get("monthly_cost_usd")) or 0 for record in duplicates)

        seats_total = to_float(primary.get("seats_total"))
        seats_used = to_float(primary.get("seats_used"))
        monthly_cost = to_float(primary.get("monthly_cost_usd")) or 0.0
        annual_cost = monthly_cost * 12

        cost_per_seat = monthly_cost / seats_total if seats_total and seats_total > 0 else None
        unused_seats = seats_total - seats_used if seats_total is not None and seats_used is not None else None
        unused_savings = unused_seats * cost_per_seat if unused_seats is not None and cost_per_seat is not None else None

        counts = access_counts.get(
            app,
            {
                "actual_access_count": 0,
                "active_access_count": 0,
                "departed_access_count": 0,
            },
        )

        owner = clean_str(primary.get("owner")) or "TBD"
        renewal_date = clean_str(primary.get("renewal_date")) or "TBD"
        sso_enabled = clean_str(primary.get("sso_enabled")) or "TBD"

        notes = []

        if duplicates:
            notes.append(f"{len(duplicates)} duplicate raw record(s), ${duplicate_monthly_cost:.2f}/mo duplicate spend")

        if owner == "TBD":
            notes.append("Missing owner")

        if renewal_date == "TBD":
            notes.append("Missing renewal date")

        if seats_total is None:
            notes.append("Non-seat-based or missing seat count")

        if counts["departed_access_count"] > 0:
            notes.append(f"{counts['departed_access_count']} departed account(s) still have access")

        if sso_enabled.lower() == "no":
            notes.append("SSO not enabled")

        clean_rows.append(
            {
                "app": app,
                "owner": owner,
                "seats_total": "" if seats_total is None else int(seats_total),
                "seats_used_source": "" if seats_used is None else int(seats_used),
                "actual_access_count": counts["actual_access_count"],
                "active_access_count": counts["active_access_count"],
                "departed_access_count": counts["departed_access_count"],
                "unused_seats_source": "" if unused_seats is None else int(unused_seats),
                "monthly_cost_usd": csv_money(monthly_cost),
                "annual_cost_usd": csv_money(annual_cost),
                "cost_per_seat_usd": csv_money(cost_per_seat),
                "estimated_unused_seat_savings_monthly_usd": csv_money(unused_savings),
                "renewal_date": renewal_date,
                "sso_enabled": sso_enabled,
                "duplicate_records": len(duplicates),
                "duplicate_monthly_cost_usd": csv_money(duplicate_monthly_cost),
                "criticality": CRITICALITY.get(app, "Medium"),
                "recommendation": app_recommendation(app, sso_enabled, unused_seats, monthly_cost, len(duplicates)),
                "notes": "; ".join(notes),
            }
        )

    cleaned_monthly_spend = sum(float(row["monthly_cost_usd"]) for row in clean_rows if row["monthly_cost_usd"])
    duplicate_savings = sum(float(row["duplicate_monthly_cost_usd"] or 0) for row in clean_rows)
    unused_seat_savings = sum(float(row["estimated_unused_seat_savings_monthly_usd"] or 0) for row in clean_rows)
    total_monthly_savings = duplicate_savings + unused_seat_savings

    savings_rows = []

    for row in clean_rows:
        duplicate_cost = float(row["duplicate_monthly_cost_usd"] or 0)
        unused_savings = float(row["estimated_unused_seat_savings_monthly_usd"] or 0)

        if duplicate_cost > 0:
            savings_rows.append(
                {
                    "category": "Duplicate subscription cleanup",
                    "app": row["app"],
                    "issue": "Duplicate subscription or raw record with no clear owner or usage",
                    "recommended_action": "Cancel the duplicate after validating the billing source",
                    "estimated_monthly_savings_usd": csv_money(duplicate_cost),
                    "estimated_annual_savings_usd": csv_money(duplicate_cost * 12),
                    "priority": "High",
                    "notes": "Immediate cleanup candidate",
                }
            )

        if unused_savings > 0:
            savings_rows.append(
                {
                    "category": "Unused seat right-sizing",
                    "app": row["app"],
                    "issue": f"{row['unused_seats_source']} unused seat(s) based on the source portfolio",
                    "recommended_action": "Reduce seats at renewal or move to a smaller plan after owner validation",
                    "estimated_monthly_savings_usd": csv_money(unused_savings),
                    "estimated_annual_savings_usd": csv_money(unused_savings * 12),
                    "priority": "High" if unused_savings >= 100 else "Medium",
                    "notes": "Savings may depend on contract terms or minimum seat commitments",
                }
            )

    risk_rows = []

    for access in enriched_access:
        if access["status"] == "departed":
            app = access["app"]
            criticality = CRITICALITY.get(app, "Medium")
            risk_rows.append(
                {
                    "risk_type": "Departed employee access",
                    "severity": "Critical" if criticality in {"Critical", "High"} else "High",
                    "app": app,
                    "user_email": access["email"],
                    "user_name": access["name"],
                    "departure_date": access["departure_date"],
                    "recommended_action": "Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket",
                    "notes": f"App criticality: {criticality}",
                }
            )

    for row in clean_rows:
        if str(row["sso_enabled"]).lower() == "no":
            risk_rows.append(
                {
                    "risk_type": "SSO not enabled",
                    "severity": "High" if row["criticality"] in {"Critical", "High"} else "Medium",
                    "app": row["app"],
                    "user_email": "",
                    "user_name": "",
                    "departure_date": "",
                    "recommended_action": "Enable SSO/SAML where available; enforce MFA and quarterly access reviews until SSO is implemented",
                    "notes": f"Criticality: {row['criticality']}",
                }
            )

        if row["owner"] == "TBD" or row["renewal_date"] == "TBD":
            risk_rows.append(
                {
                    "risk_type": "Missing ownership or renewal metadata",
                    "severity": "High" if row["criticality"] in {"Critical", "High"} else "Medium",
                    "app": row["app"],
                    "user_email": "",
                    "user_name": "",
                    "departure_date": "",
                    "recommended_action": "Assign a business owner, confirm billing ownership, and add the renewal date to the SaaS register",
                    "notes": "Governance gap that prevents proactive renewals and cost control",
                }
            )

    departed_access_count = len([row for row in risk_rows if row["risk_type"] == "Departed employee access"])
    no_sso_apps = [row["app"] for row in clean_rows if str(row["sso_enabled"]).lower() == "no"]

    savings_rows = sorted(
        savings_rows,
        key=lambda row: float(row["estimated_monthly_savings_usd"]),
        reverse=True,
    )

    severity_order = {
        "Critical": 0,
        "High": 1,
        "Medium": 2,
        "Low": 3,
    }

    risk_rows = sorted(
        risk_rows,
        key=lambda row: (
            severity_order.get(str(row["severity"]), 99),
            str(row["app"]),
            str(row["user_email"]),
        ),
    )

    top_savings = savings_rows[:8]

    critical_risks = [row for row in risk_rows if row["severity"] == "Critical"][:12]

    upcoming = []
    today = date.today()

    for row in clean_rows:
        renewal = parse_date(str(row["renewal_date"]))
        if renewal:
            days_until_renewal = (renewal - today).days
            if 0 <= days_until_renewal <= 45:
                upcoming.append(
                    {
                        "days_until_renewal": days_until_renewal,
                        "app": row["app"],
                        "renewal_date": row["renewal_date"],
                        "monthly_cost_usd": row["monthly_cost_usd"],
                        "recommendation": row["recommendation"],
                    }
                )

    upcoming.sort(key=lambda row: row["days_until_renewal"])

    checklist_md = """# Reusable SaaS Onboarding / Offboarding Checklist

## New Hire Onboarding

1. Confirm hiring manager, department, role, start date, location/time zone, and required systems.
2. Create the Google Workspace account and enforce MFA before any app provisioning.
3. Add the user to baseline tools only when required: Google Workspace, Slack, 1Password, Notion, and Zoom.
4. Provision role-based tools through approved groups, not one-off manual grants:
   - Engineering: GitHub, AWS, Unity Pro, Perforce Helix Core, Linear/Jira.
   - Art/Design: Adobe Creative Cloud, Figma, Miro, Unity Pro.
   - Production: Jira/Linear, Notion, Slack, Zoom.
   - Marketing/Community: HubSpot, Discord Nitro, Figma.
5. Record each app, approval, owner, seat assigned, and renewal impact in the SaaS source of truth.
6. Confirm SSO/MFA status for every provisioned system.
7. Send a Day 1 access summary to the hiring manager for confirmation.

## Employee Offboarding

1. Open an offboarding ticket with HR/manager, departure date, last working day, and manager owner.
2. Suspend Google Workspace and transfer mailbox, Drive files, calendar ownership, and shared documents.
3. Revoke baseline tools: Slack, 1Password, Notion, and Zoom.
4. Revoke role-based tools from the access register: GitHub, AWS, Unity Pro, Perforce, Adobe, Figma, Jira, Linear, HubSpot, Miro, and Discord.
5. Transfer owned assets: repositories, cloud resources, design files, docs, automations, dashboards, and billing ownership.
6. Rotate shared secrets when the user had access to 1Password vaults, AWS credentials, deploy keys, or production systems.
7. Recover hardware and remove device management profiles where applicable.
8. Mark paid seats as reusable or reduce seats at the next renewal.
9. Require manager sign-off in the offboarding ticket.
10. Run a 7-day post-offboarding access audit.

## Quarterly SaaS Governance Review

1. Export the SaaS portfolio, HR roster, and app access records.
2. Run the SaaS cleanup script.
3. Review duplicate tools, unused seats, orphaned accounts, no-SSO apps, and upcoming renewals.
4. Send findings to IT, Finance, and app owners.
5. Update the source of truth after remediation.
"""

    report = f"""# Twin Hearth Studios — SaaS Portfolio Cleanup & IT Access Review

## 1. Executive Summary

I normalized the provided SaaS portfolio, employee roster, and app-access exports into a clean source of truth and identified immediate savings and security risks.

- Raw SaaS records reviewed: **{len(saas_raw)}**
- Normalized SaaS applications: **{len(clean_rows)}**
- Current raw monthly spend: **{md_money(raw_monthly_spend)}** / month (**{md_money(raw_monthly_spend * 12)}** / year)
- Cleaned monthly run-rate after removing duplicate subscription records: **{md_money(cleaned_monthly_spend)}** / month (**{md_money(cleaned_monthly_spend * 12)}** / year)
- Estimated monthly savings opportunity: **{md_money(total_monthly_savings)}** / month (**{md_money(total_monthly_savings * 12)}** / year)
- Departed employees with active SaaS access: **{len(departed_employees)} users / {departed_access_count} access records**
- Apps without SSO enabled: **{len(no_sso_apps)}**

## 2. Methodology & Assumptions

- App names were normalized to remove casing and naming inconsistencies such as `slack` vs `Slack`.
- Savings are estimated using `monthly_cost / seats_total * unused_seats` where seat data exists.
- AWS was treated as a non-seat-based cloud spend item.
- Departed-user access is treated as a security issue first and is not double-counted separately in the headline savings number.
- Actual contract terms, annual commitments, and minimum seat tiers may affect when savings can be realized.

## 3. Clean SaaS Source of Truth

A clean CSV has been generated at `/output/saas_portfolio_clean.csv`.

{md_table(clean_rows, ['app', 'owner', 'seats_total', 'seats_used_source', 'active_access_count', 'departed_access_count', 'monthly_cost_usd', 'annual_cost_usd', 'sso_enabled', 'recommendation'])}

## 4. Savings Opportunities

A detailed CSV has been generated at `/output/savings_opportunities.csv`.

Top opportunities:

{md_table(top_savings, ['category', 'app', 'issue', 'recommended_action', 'estimated_monthly_savings_usd', 'estimated_annual_savings_usd', 'priority'])}

## 5. Access & Security Risks

A detailed CSV has been generated at `/output/access_security_risks.csv`.

Key risks:

- Departed employees still have access to collaboration, engineering, art, and production tools.
- Several operationally important apps do not have SSO enabled.
- AWS has spend but no seat count or renewal date, so it needs a separate cloud governance process.
- The duplicate Slack record has no owner, no renewal date, no usage, and no SSO flag.

Critical/high-priority examples:

{md_table(critical_risks, ['risk_type', 'severity', 'app', 'user_email', 'user_name', 'recommended_action'])}

## 6. Cut / Keep / Renew Recommendations

### Cut immediately after billing validation

- Duplicate `slack` record/subscription: no owner, no renewal date, 0 used seats, estimated **$72.00/month** savings.

### Right-size before renewal

- Unity Pro, Adobe Creative Cloud, HubSpot, Zoom, Figma, Jira, Miro, Perforce, GitHub, Google Workspace, Notion, Linear, and 1Password.
- Prioritize large-dollar renewals first: Unity Pro, Adobe Creative Cloud, HubSpot, and Zoom.

### Keep but remediate security/governance

- AWS: keep, but add owner review, budget alerts, resource tagging, and monthly cloud cost reporting.
- Notion, Unity Pro, Perforce Helix Core, Linear, Miro, and Discord Nitro: enable SSO where possible or enforce MFA and quarterly reviews.

## 7. Upcoming Renewal Focus

{md_table(upcoming, ['days_until_renewal', 'app', 'renewal_date', 'monthly_cost_usd', 'recommendation'])}

## 8. Reusable Onboarding / Offboarding Checklist

The full checklist has been generated at `/output/onboarding_offboarding_checklist.md`.

Summary:

- Use Google Workspace as the identity starting point.
- Provision by role-based groups, not one-off manual grants.
- Require manager approval for every paid app.
- Maintain a SaaS register with app owner, billing owner, seat count, renewal date, and SSO status.
- Offboarding must revoke baseline apps, role-based apps, shared secrets, cloud access, source code access, and asset ownership.
- Run a 7-day post-offboarding audit.

## 9. AI Usage

I used ChatGPT to assist with CSV normalization strategy, access reconciliation, report drafting, and the reusable onboarding/offboarding checklist. I reviewed the calculations and recommendations against the source data before submission.

## 10. Suggested AI / Automation Operating Model

A lightweight production version of this workflow could run weekly or before every renewal window:

    HRIS / employee export + SaaS exports + app access exports
            ↓
    Scheduled Python script, cron job, GitHub Action, Make, or Zapier workflow
            ↓
    Checks:
    - departed users with active access
    - unused seats
    - duplicate apps/subscriptions
    - upcoming renewals
    - apps without SSO/MFA
            ↓
    AI-assisted summary:
    - executive summary
    - risk prioritization
    - suggested KB/remediation steps
            ↓
    Slack / email / ticket creation for IT, Finance, and app owners

This reduces manual reconciliation, improves offboarding quality, and creates a repeatable SaaS governance process.

## 11. 30/60/90 Day IT Plan

### First 30 days

- Revoke all departed-employee access.
- Validate and cancel the duplicate Slack subscription/record.
- Assign owners to every SaaS app and confirm billing ownership.
- Review upcoming renewals before auto-renewal.

### First 60 days

- Implement role-based access groups for baseline and department-specific tools.
- Enable SSO/MFA for high-risk systems where available.
- Build a renewal calendar shared with Finance and app owners.

### First 90 days

- Automate weekly SaaS access reconciliation.
- Add quarterly access reviews for critical apps.
- Track SaaS spend, renewal dates, SSO status, and app owners in a single source of truth.
"""

    pr_body = f"""# Submission

- **Name:** David Gomez
- **Email:** abatechlatam@gmail.com
- **Time spent:** Approximately 2.5 hours

## How I used AI

I used ChatGPT to assist with CSV normalization strategy, access reconciliation, report drafting, and the reusable onboarding/offboarding checklist. All calculations and recommendations were reviewed against the provided source data.

## Key findings (savings, orphaned access, risks)

- Normalized **{len(saas_raw)} raw SaaS records** into **{len(clean_rows)} clean SaaS applications**.
- Current raw SaaS spend is **{md_money(raw_monthly_spend)}/month** or **{md_money(raw_monthly_spend * 12)}/year**.
- Estimated savings opportunity is **{md_money(total_monthly_savings)}/month** or **{md_money(total_monthly_savings * 12)}/year**, subject to contract terms.
- Found **{departed_access_count} active access records** belonging to **{len(departed_employees)} departed employees**.
- Found **{len(no_sso_apps)} apps** without SSO enabled.

## Trade-offs / assumptions

- Savings are estimated using monthly cost divided by seat count where seat data exists.
- AWS was treated separately because it does not follow a seat-based licensing model in the source data.
- Departed-user removals are treated as security remediation first and are not double-counted separately in the headline savings total.
- Some savings may depend on vendor contract terms, annual commitments, or minimum seat tiers.

## Checklist

- [x] Clean SaaS source of truth in `/output/`
- [x] Identified unused seats, departed-employee access, and duplicate/over-provisioned tools with estimated savings
- [x] Access & security risks (no SSO, orphaned accounts) called out
- [x] Reusable onboarding/offboarding checklist
- [x] Noted how AI was used
"""

    write_csv(
        OUTPUT_DIR / "saas_portfolio_clean.csv",
        clean_rows,
        [
            "app",
            "owner",
            "seats_total",
            "seats_used_source",
            "actual_access_count",
            "active_access_count",
            "departed_access_count",
            "unused_seats_source",
            "monthly_cost_usd",
            "annual_cost_usd",
            "cost_per_seat_usd",
            "estimated_unused_seat_savings_monthly_usd",
            "renewal_date",
            "sso_enabled",
            "duplicate_records",
            "duplicate_monthly_cost_usd",
            "criticality",
            "recommendation",
            "notes",
        ],
    )

    write_csv(
        OUTPUT_DIR / "savings_opportunities.csv",
        savings_rows,
        [
            "category",
            "app",
            "issue",
            "recommended_action",
            "estimated_monthly_savings_usd",
            "estimated_annual_savings_usd",
            "priority",
            "notes",
        ],
    )

    write_csv(
        OUTPUT_DIR / "access_security_risks.csv",
        risk_rows,
        [
            "risk_type",
            "severity",
            "app",
            "user_email",
            "user_name",
            "departure_date",
            "recommended_action",
            "notes",
        ],
    )

    (OUTPUT_DIR / "onboarding_offboarding_checklist.md").write_text(checklist_md, encoding="utf-8")
    (OUTPUT_DIR / "saas_portfolio_review.md").write_text(report, encoding="utf-8")
    (OUTPUT_DIR / "pull_request_body.md").write_text(pr_body, encoding="utf-8")

    print("Done. Generated files:")

    for path in sorted(OUTPUT_DIR.iterdir()):
        print(f"- {path.relative_to(ROOT)}")

    print()
    print(f"Raw monthly spend: {md_money(raw_monthly_spend)}")
    print(f"Cleaned monthly spend: {md_money(cleaned_monthly_spend)}")
    print(f"Estimated monthly savings opportunity: {md_money(total_monthly_savings)}")
    print(f"Departed-user access records: {departed_access_count}")
    print(f"Apps without SSO: {len(no_sso_apps)}")


if __name__ == "__main__":
    main()