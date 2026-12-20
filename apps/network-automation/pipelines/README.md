# Pipelines

CI for every change to templates, data or policy:

1. Lint (YAML, Jinja, Python).
2. Render the configuration for the affected devices and publish the diff.
3. Deploy the result to a containerlab topology and run the post-change checks.
4. On merge, run the production deployment job with commit confirmed.

Workflow files live in `.github/workflows/` at the repository root.
