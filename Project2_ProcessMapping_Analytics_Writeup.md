# Project: Clinical Workflow Process Mapping & Analytics — Patient Referral Pathway

**Prepared by:** Nicholas Steven
**Target Role:** Business Process & Data Analyst — University Health Network
**GitHub Repo:** https://github.com/nicholasstevenr/UHN-health-data-project
**Looker Studio Link:** [Pending publish — UHN Data Governance Dashboard]

---

## Problem Statement

Business process analysis at a complex multi-site hospital network like UHN requires both qualitative process mapping and quantitative data analysis to identify where workflows are breaking down. This project applies the full suite of business process & data analyst competencies — requirements gathering, workflow/data mapping using Visio-equivalent notation, and quantitative cycle-time analysis — to a synthetic patient outpatient referral pathway at a multi-specialty clinic, producing actionable findings for process redesign.

---

## Approach

1. **Requirements gathering (simulation):** Documented the as-is referral pathway by defining process actors (referring physician, referral coordinator, specialist, patient), decision points, handoffs, and data elements exchanged at each step — structured as a RACI matrix and swim-lane diagram.
2. **Data mapping:** Mapped each referral step to the corresponding data elements in source systems (EMR referral module, scheduling system, patient portal), identifying where data gaps and manual re-entry create error risk.
3. **Cycle-time analysis (Python):** Computed step-by-step cycle times from 5,000 synthetic referral records:
   - Referral sent → Referral acknowledged (hours)
   - Acknowledged → Appointment scheduled (days)
   - Scheduled → First appointment (days)
   - First appointment → Specialist report to referring physician (days)
4. **Bottleneck identification:** Applied Little's Law and flow efficiency analysis to identify the step with the highest proportion of total elapsed time and variability.
5. **To-be recommendations:** Drafted 3 process redesign proposals with projected cycle time improvements, framed for stakeholder presentation (executive summary + supporting data).

---

## Tools Used

- **Python (pandas, numpy, matplotlib):** Cycle-time distribution analysis, flow efficiency, bottleneck identification
- **Microsoft Visio notation (concepts):** Swim-lane diagram and BPMN-style process mapping documented in structured format
- **Excel / SharePoint-compatible outputs:** Summary tables formatted for SharePoint upload and stakeholder review
- **Business process methods:** RACI matrix, swim-lane, Little's Law, flow efficiency

---

## Measurable Outcome / Impact

- Cycle-time analysis identified the "acknowledged → scheduled" step as the dominant bottleneck: median 14 days, 90th percentile 31 days — 58% of total referral pathway time
- Variability analysis showed P90/P50 ratio of 2.2× at the bottleneck step, indicating systemic process inconsistency rather than case-complexity-driven variation
- Process redesign proposal projected a 38% reduction in median cycle time (from 24 days to 15 days) by automating acknowledgement notifications and standardising scheduling templates
- Stakeholder presentation format mirrors UHN's business case template for operational improvement initiatives
