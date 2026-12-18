# Cloud Governance Study Notes

These original notes describe governance practices for cloud platforms such as AWS. They focus on accountability, identity, logging, data protection, and cost visibility. They are study notes, not vendor exam questions.

## Why cloud governance exists

Cloud platforms such as AWS make it fast to create accounts, networks, storage, and compute. Speed without governance produces unused resources, unclear ownership, and inconsistent security settings. Governance sets the rules for who may create resources, which configurations are allowed, how activity is recorded, and how spend is attributed.

A workable model separates platform ownership from workload ownership. A central team may define identity, logging, and network baselines. Application teams then deploy within those guardrails.

## Shared responsibility

On cloud platforms such as AWS, the provider secures the underlying facilities, hardware, and core cloud services. The customer remains responsible for identities, data classification, application configuration, and how services are used. The exact split depends on whether a service is infrastructure, a managed platform, or a fully managed offering.

A common mistake is to assume that using a managed database or object store transfers all security duties. Encryption settings, public access, backup retention, and key management often remain customer decisions.

## Identity and access

Identity is the control plane of cloud governance. Human users and workloads should authenticate through a central identity source where possible. Permissions should follow least privilege and be granted to roles rather than long-lived personal keys.

Useful practices include:

- Separate everyday user roles from privileged administrator roles.
- Require multifactor authentication for console and privileged access.
- Prefer short-lived credentials for automation.
- Review unused roles, access keys, and cross-account trusts.
- Record who approved elevated access and when it expires.

On cloud platforms such as AWS, IAM policies, permission boundaries, and service control policies can limit what accounts and roles are allowed to do.

## Account structure and guardrails

Multiple accounts or projects help isolate environments such as production, staging, and sandbox. Guardrails can deny public storage, require encryption, or restrict unused regions. Guardrails should be few, understandable, and tested so they block unsafe patterns without blocking legitimate delivery.

Tagging supports ownership and cost allocation. A minimum tag set often includes owner, environment, data classification, and cost center. Untagged resources should be treated as a governance defect, not as an acceptable default.

## Logging, monitoring, and evidence

Governance depends on evidence. Administrative activity, authentication events, and configuration changes should be logged to a protected location that workload administrators cannot silently alter. On cloud platforms such as AWS, services such as CloudTrail and CloudWatch are commonly used for this purpose.

Logs are useful only if someone reviews them or automated detections do. Retention periods should match investigation and compliance needs. Time synchronization and consistent account identifiers make later analysis possible.

## Data protection

Classify data before choosing storage and sharing patterns. Encrypt data at rest and in transit. Limit public endpoints. Keep backups, and test restoration. Customer-managed keys give more control over rotation and access, but they also create operational duties.

Object storage deserves special attention because a single policy error can expose data. Block public access by default, review bucket policies, and monitor for unexpected sharing.

## Cost and lifecycle

Cloud cost is a governance concern because unused resources waste budget and expand the attack surface. Owners should be able to see spend by account, service, and tag. Lifecycle rules can expire temporary snapshots, incomplete uploads, and forgotten development environments.

Budgets and alerts notify owners before spend drifts. Cost reviews should ask whether each major resource still has a business purpose.

## Change and review

Infrastructure as code makes cloud changes reviewable. Proposed changes can be inspected for open security groups, missing encryption, or overly broad roles before they reach production. Periodic reviews should confirm that guardrails, identity, logging, and tagging still match how the organization actually uses cloud platforms such as AWS.
