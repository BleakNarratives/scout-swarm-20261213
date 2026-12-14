# Cron install (manual approval required)

Jobs in `cron_jobs.json` ship **disabled**. To enable:
1. Review prompts/schedules.
2. Use ZeroClaw `cron_add` (job_type=agent) per job, or `cron_update` to enable.
3. Verify first run with `cron_runs` before trusting the schedule.

No job posts to Substack/LinkedIn/HN/Reddit. Phase 3 requires separate explicit approval + vault credentials.
