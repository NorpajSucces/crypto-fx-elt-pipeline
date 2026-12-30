# Stage 0 Validation

## Scope

Record evidence for AWS account access, cost controls, and the resources needed
before implementing the extract and load workflow.

## Verified Findings

| Check | Result | Evidence |
| --- | --- | --- |
| AWS Console access | Confirmed | The project owner's screenshot shows Console Home for an AWS project. |
| AWS experience and project Region | `The new AWS experience`, `ap-southeast-2` (Sydney) | The project owner shared the Region and experience reported by the AWS onboarding prompt. |
| Account plan and credit balance | Free Plan, USD 100.00 in credits, and USD 0.00 due | The AWS Settings Billing screenshot shared on 2026-12-24 shows 183 days remaining and a displayed plan end date of 2027-06-24. |
| AWS Budgets | `crypto-fx-elt-monthly` created with a USD 5 monthly budget and an actual-cost alert at 100% | The review screen shows the alert threshold, and the Budgets overview shows successful creation and the USD 5 budget amount. |
| S3 bucket creation | Confirmed | The S3 console shows successful bucket creation and an empty Objects tab. |
| S3 Region and public access | `ap-southeast-2` with all four bucket-level Block Public Access settings enabled | AWS CLI `head-bucket` returned the Sydney Region, and `get-public-access-block` returned `true` for all four settings. |
| Glue Data Catalog | Database `raw` created in `ap-southeast-2` | Catalog explorer shows `raw` under `AWSDataCatalog`, with zero tables and no database location set. The console URL shows the Sydney Region. |
| Athena workgroup | `crypto-fx-elt` created with IAM authentication and a 100 MB per-query scan limit | The Athena workgroup details show IAM authentication and the 100 MB limit in Execution controls. |
| Athena SQL execution | `SELECT 1 AS smoke_test` completed | Query editor shows `Completed` and one row with `smoke_test = 1`. The workgroup and result path are outside the screenshot. |
| Athena result output | Query output exists under the S3 `athena-results/` prefix | The S3 console shows a CSV result and its matching `.csv.metadata` file. |
| Local AWS access | Named CLI profile `crypto-fx-elt` uses `ap-southeast-2` and resolves to the intended project account | PowerShell shows the configured Region and a successful `aws sts get-caller-identity` response after browser-based login. |

## Pending Checks

| Check | Expected evidence |
| --- | --- |
| Budget email delivery | At least one intended recipient shows `Active` in the budget details. |
| Budget credit filter | The budget scope shows that the `Credit` charge type is excluded. The initial filter attempt returned no available values. |

## Local Setup Decision

Use the AWS Management Console and AWS CLI for the manual setup. The Agent
Toolkit for AWS banner offers an optional integration that lets a coding agent
use AWS tools under the caller's IAM permissions. The pipeline uses the AWS CLI
profile and does not require the toolkit.

## References

- [AWS Free Tier FAQ](https://aws.amazon.com/free/free-tier-faqs/)
- [New AWS sign-up and local CLI access](https://docs.aws.amazon.com/accounts/latest/reference/sign-in-new.html)
- [Agent Toolkit for AWS overview](https://docs.aws.amazon.com/agent-toolkit/latest/userguide/what-is-agent-toolkit.html)
