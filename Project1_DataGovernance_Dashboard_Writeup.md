# Project: Hospital Data Governance Dashboard — Data Quality & Stewardship KPIs

**Prepared by:** Nicholas Steven
**Target Role:** Business Process & Data Analyst — University Health Network
**GitHub Repo:** https://github.com/nicholasstevenr/UHN-health-data-project
**Looker Studio Link:** [Pending publish — UHN Data Governance Dashboard]

---

## Problem Statement

Becoming a data-driven, insight-enabled learning health system requires visibility into the quality and governance of data assets across clinical and operational systems. Without a unified view of data quality metrics, metadata completeness, and stewardship accountability, teams cannot prioritize remediation or demonstrate improvements over time. This project builds the kind of data governance intelligence layer that UHN's Data Strategy, Governance & Analytics Team produces — a Looker Studio dashboard tracking data quality KPIs across multiple simulated hospital source systems.

---

## Approach

1. Mapped synthetic data assets across five simulated clinical source systems (EMR, ADT, lab, pharmacy, scheduling) to a metadata registry, capturing: system name, data owner, steward, last validated date, and key data elements.
2. Scored each data domain on four governance dimensions using Python:
   - **Completeness:** % of required fields populated
   - **Timeliness:** % of records updated within expected SLA window
   - **Accuracy:** % passing business rule validation checks
   - **Ownership clarity:** % of data elements with assigned steward
3. Tracked open data quality issues, remediation status, and time-to-resolve as governance process metrics.
4. Built Looker Studio dashboard with:
   - Overall data health scorecard by source system and domain
   - Trend line showing data quality score improvement over time
   - Open issue log with priority, owner, and age-in-days
   - Stewardship accountability matrix (system × governance dimension)

---

## Tools Used

- **Python (pandas):** Governance scoring, metadata registry aggregation, issue tracking
- **Looker Studio:** Dashboard design — scorecard, trends, accountability matrix
- **Microsoft Excel / SharePoint (concepts):** Metadata registry design follows SharePoint-compatible structure used in enterprise data governance programs
- **Data governance framework:** Dimensions aligned to DAMA-DMBOK standards

---

## Measurable Outcome / Impact

- Dashboard identified the pharmacy data domain as the lowest-scoring system (completeness 71%, ownership clarity 58%) — directly actionable for data stewardship assignment
- Governance trend line showed a simulated 12-point improvement in overall data health score over 6 months following targeted remediation sprints
- Open issue aging analysis revealed 34% of issues unresolved beyond 30 days — surfacing a process gap in escalation protocols
- Dashboard design follows UHN's data strategy mandate: making data assets visible and accountable across all 10 hospital sites
