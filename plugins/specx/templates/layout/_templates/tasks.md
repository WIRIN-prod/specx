# Task fields

Each entry in `tasks.json` has these fields.

| Field | Meaning |
|---|---|
| `id` | Stable ID, for example `AUTH-LOGIN-T1`. Never reused. |
| `title` | One line. |
| `type` | `feature`, `bug`, `chore`, or `spike`. |
| `spec` | Path of the spec that describes the task, relative to `.specx/`. |
| `milestone` | Milestone ID, or `null`. |
| `status` | `draft`, `todo`, `in-progress`, `blocked`, `in-review`, `done`, or `cancelled`. |
| `priority` | `urgent`, `high`, `medium`, or `low`. A missing value means `medium`. |
| `rank` | A whole number from 1, or absent. Unique within the same `status` and `priority`. Only ranked tasks are checked. |
| `depends_on` | IDs that must be `done` or `in-review` before the task starts. |
| `files` | Paths the task may change. Required when the status is `todo`. |
| `agent` | Name of the agent that works on the task, or `null`. |
| `branch` | Git branch of the task, or `null`. |
| `pr` | Pull request URL, or `null`. |
| `updated` | UTC time of the last change. Set by `specx.py`. |
| `log` | Dated entries written by `specx.py task set --note`. |
