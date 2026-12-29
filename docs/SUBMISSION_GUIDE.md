# Submission guide | Bounty #106

## Ready for review
Private hosted demo: https://dhanvee-cohort-bi-gowhar.chattydelta8.chatgpt.site

This hosted Site is owner-only by default. It is a synthetic proof of implementation, not official Dhanvee production analytics. Before entering a demo URL in the bounty form, confirm that reviewers have authorized access. The static dashboard is also included in the project and can be hosted from the approved GitHub repository.

## When the official repository is announced
Use the exact link posted by the cohort team. Follow the repository's CONTRIBUTING rules and adapt the data contract. For a new authorized personal demo repository only, you can initialize and push the extracted project using the commands below. The official PR must target the actual program repository, not this personal demo.

```powershell
git init
git add .
git commit -m "feat: add reproducible fintech cohort analytics and BI"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_APPROVED_REPO.git
git push -u origin main
```

For an official existing repository, clone or fork it first and create a branch, then copy the relevant new files rather than initializing an unrelated replacement. Do not upload real data or secrets. Test, push the branch, open the PR and retain the real URL from GitHub.

## Bounty form

- **GitHub PR / Repository URL (required):** paste the verified official PR URL after opening it. An example/placeholder is not a valid deliverable.
- **Live Demo URL (optional):** paste an approved reviewer-accessible dashboard link. Do not supply the private demo link to external reviewers unless access is arranged.
- **LinkedIn Post URL (optional):** leave blank unless you actually publish a relevant post.
- **Implementation notes:** adapt the following only to the verified stage and actual dataset. At the demo stage, use:

> Developed a reproducible fintech cohort BI pipeline using Python and SQLite SQL, with validated ingestion, ordered 14-day activation funnel, maturity-adjusted weekly retention, segmented KPIs, reconciliation checks and an interactive dashboard with CSV export. The implementation includes an executable analysis notebook and concise executive dossier. All 25 Python and 7 JavaScript tests passed locally. The current demonstration uses synthetic data; official repository integration, approved-data reconciliation and PR acceptance are pending.

After official integration, substitute verified results and the actual PR/CI links. Do not represent synthetic results as Dhanvee outcomes. At least one accepted PR or an analytics dossier under the program's rules remains required.
