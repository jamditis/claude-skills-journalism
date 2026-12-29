---
type: Credential
title: "the workflow token"
description: "GitHub Actions creates GITHUB_TOKEN for each job; the stamp workflow uses it to push."
source: [".github/workflows/updated-stamp.yml", "https://docs.github.com/en/actions/concepts/security/github_token"]
verified: 2026-12-29
timestamp: 2026-12-29
tags: [ci, credential]
---
# the workflow token

- **Name:** `GITHUB_TOKEN`
- **Where it comes from:** GitHub Actions creates one for each job and it expires
  with the job. Nobody stores or rotates it.
- **What it can do:** only what the workflow's `permissions` block grants. The
  last-updated stamp workflow asks for `contents: write` so that it can push the
  stamped pages.

This is a worked example of a credential concept. It records the name, the origin,
and the scope of a key, and never its value. See [tests and CI](testing.md).
