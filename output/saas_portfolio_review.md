# Twin Hearth Studios — SaaS Portfolio Cleanup & IT Access Review

## 1. Executive Summary

I normalized the provided SaaS portfolio, employee roster, and app-access exports into a clean source of truth and identified immediate savings and security risks.

- Raw SaaS records reviewed: **17**
- Normalized SaaS applications: **16**
- Current raw monthly spend: **$8,557.00** / month (**$102,684.00** / year)
- Cleaned monthly run-rate after removing duplicate subscription records: **$8,485.00** / month (**$101,820.00** / year)
- Estimated monthly savings opportunity: **$2,582.50** / month (**$30,990.00** / year)
- Departed employees with active SaaS access: **3 users / 17 access records**
- Apps without SSO enabled: **6**

## 2. Methodology & Assumptions

- App names were normalized to remove casing and naming inconsistencies such as `slack` vs `Slack`.
- Savings are estimated using `monthly_cost / seats_total * unused_seats` where seat data exists.
- AWS was treated as a non-seat-based cloud spend item.
- Departed-user access is treated as a security issue first and is not double-counted separately in the headline savings number.
- Actual contract terms, annual commitments, and minimum seat tiers may affect when savings can be realized.

## 3. Clean SaaS Source of Truth

A clean CSV has been generated at `/output/saas_portfolio_clean.csv`.

| app | owner | seats_total | seats_used_source | active_access_count | departed_access_count | monthly_cost_usd | annual_cost_usd | sso_enabled | recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1Password | mia.rossi@twinhearth.com | 40 | 38 | 13 | 1 | 320.00 | 3840.00 | yes | Renew only after right-sizing unused seats |
| AWS | diego.santos@twinhearth.com |  |  | 2 | 0 | 1800.00 | 21600.00 | yes | Keep, but add owner review, tagging, budget alerts, and monthly cost reporting |
| Adobe Creative Cloud | marcus.liu@twinhearth.com | 10 | 4 | 4 | 1 | 600.00 | 7200.00 | yes | Renew only after right-sizing unused seats |
| Discord Nitro | nora.webb@twinhearth.com | 5 | 5 | 1 | 0 | 50.00 | 600.00 | no | Keep and review quarterly |
| Figma | marcus.liu@twinhearth.com | 20 | 9 | 6 | 1 | 300.00 | 3600.00 | yes | Renew only after right-sizing unused seats |
| GitHub | priya.nair@twinhearth.com | 25 | 22 | 4 | 1 | 525.00 | 6300.00 | yes | Renew only after right-sizing unused seats |
| Google Workspace | mia.rossi@twinhearth.com | 45 | 40 | 13 | 3 | 540.00 | 6480.00 | yes | Renew only after right-sizing unused seats |
| HubSpot | emma.clarke@twinhearth.com | 5 | 2 | 2 | 0 | 450.00 | 5400.00 | yes | Renew only after right-sizing unused seats |
| Jira | sofia.marin@twinhearth.com | 30 | 14 | 3 | 1 | 225.00 | 2700.00 | yes | Renew only after right-sizing unused seats |
| Linear | sofia.marin@twinhearth.com | 25 | 20 | 4 | 1 | 200.00 | 2400.00 | no | Renew only after right-sizing unused seats |
| Miro | yuki.tanaka@twinhearth.com | 15 | 6 | 4 | 0 | 120.00 | 1440.00 | no | Keep, but reduce unused seats at the next renewal |
| Notion | ana.reyes@twinhearth.com | 40 | 35 | 13 | 3 | 400.00 | 4800.00 | no | Keep only with SSO/MFA remediation and a formal access review |
| Perforce Helix Core | priya.nair@twinhearth.com | 20 | 16 | 5 | 1 | 400.00 | 4800.00 | no | Keep only with SSO/MFA remediation and a formal access review |
| Slack | ana.reyes@twinhearth.com | 40 | 38 | 13 | 3 | 290.00 | 3480.00 | yes | Keep the primary subscription and cancel the duplicate after billing validation |
| Unity Pro | priya.nair@twinhearth.com | 12 | 6 | 3 | 1 | 2040.00 | 24480.00 | no | Keep only with SSO/MFA remediation and a formal access review |
| Zoom | mia.rossi@twinhearth.com | 15 | 3 | 3 | 0 | 225.00 | 2700.00 | yes | Renew only after right-sizing unused seats |


## 4. Savings Opportunities

A detailed CSV has been generated at `/output/savings_opportunities.csv`.

Top opportunities:

| category | app | issue | recommended_action | estimated_monthly_savings_usd | estimated_annual_savings_usd | priority |
| --- | --- | --- | --- | --- | --- | --- |
| Unused seat right-sizing | Unity Pro | 6 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 1020.00 | 12240.00 | High |
| Unused seat right-sizing | Adobe Creative Cloud | 6 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 360.00 | 4320.00 | High |
| Unused seat right-sizing | HubSpot | 3 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 270.00 | 3240.00 | High |
| Unused seat right-sizing | Zoom | 12 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 180.00 | 2160.00 | High |
| Unused seat right-sizing | Figma | 11 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 165.00 | 1980.00 | High |
| Unused seat right-sizing | Jira | 16 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 120.00 | 1440.00 | High |
| Unused seat right-sizing | Perforce Helix Core | 4 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 80.00 | 960.00 | Medium |
| Unused seat right-sizing | Miro | 9 unused seat(s) based on the source portfolio | Reduce seats at renewal or move to a smaller plan after owner validation | 72.00 | 864.00 | Medium |


## 5. Access & Security Risks

A detailed CSV has been generated at `/output/access_security_risks.csv`.

Key risks:

- Departed employees still have access to collaboration, engineering, art, and production tools.
- Several operationally important apps do not have SSO enabled.
- AWS has spend but no seat count or renewal date, so it needs a separate cloud governance process.
- The duplicate Slack record has no owner, no renewal date, no usage, and no SSO flag.

Critical/high-priority examples:

| risk_type | severity | app | user_email | user_name | recommended_action |
| --- | --- | --- | --- | --- | --- |
| Departed employee access | Critical | 1Password | carlos.mendez@twinhearth.com | Carlos Mendez | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | GitHub | carlos.mendez@twinhearth.com | Carlos Mendez | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Google Workspace | carlos.mendez@twinhearth.com | Carlos Mendez | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Google Workspace | hannah.kim@twinhearth.com | Hannah Kim | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Google Workspace | oliver.grant@twinhearth.com | Oliver Grant | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Jira | oliver.grant@twinhearth.com | Oliver Grant | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Notion | carlos.mendez@twinhearth.com | Carlos Mendez | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Notion | hannah.kim@twinhearth.com | Hannah Kim | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Notion | oliver.grant@twinhearth.com | Oliver Grant | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Perforce Helix Core | carlos.mendez@twinhearth.com | Carlos Mendez | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |
| Departed employee access | Critical | Unity Pro | carlos.mendez@twinhearth.com | Carlos Mendez | Revoke access immediately, transfer ownership/assets where needed, and confirm completion in the offboarding ticket |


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

| days_until_renewal | app | renewal_date | monthly_cost_usd | recommendation |
| --- | --- | --- | --- | --- |
| 7 | Jira | 2026-06-12 | 225.00 | Renew only after right-sizing unused seats |
| 13 | Miro | 2026-06-18 | 120.00 | Keep, but reduce unused seats at the next renewal |
| 15 | Unity Pro | 2026-06-20 | 2040.00 | Keep only with SSO/MFA remediation and a formal access review |
| 20 | Zoom | 2026-06-25 | 225.00 | Renew only after right-sizing unused seats |
| 26 | Notion | 2026-07-01 | 400.00 | Keep only with SSO/MFA remediation and a formal access review |
| 40 | Slack | 2026-07-15 | 290.00 | Keep the primary subscription and cancel the duplicate after billing validation |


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
