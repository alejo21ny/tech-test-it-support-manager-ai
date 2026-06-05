# Reusable SaaS Onboarding / Offboarding Checklist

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
