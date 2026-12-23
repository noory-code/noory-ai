# Skill Effectiveness Metrics

## Overview

Flutter Cask has 34 skills, and there is no measurement of which ones are actually useful. This document
proposes metrics for judging that and for deciding where to spend maintenance effort.

It is a plan, not a description of something running. Development is paused, no data is being collected,
and the response times below are not commitments.

## Goals

1. **Set priorities**: which skills to update first when packages change
2. **Choose a direction**: which categories to extend (Firebase? Testing? A new one?)
3. **Weigh maintenance cost**: whether a rarely used skill is worth maintaining

## Metrics framework

### Primary metrics (can be collected now)

#### From GitHub

- **Issues and feedback**: how often each skill is mentioned
  - Structured feedback through the issue templates
  - Skill names found in free-form issues

- **Skill requests**: which categories and packages people ask for

- **Documentation views**: visits to the skill directories, from the repository's traffic page

#### From the community

- **Repository stars and forks**: interest in the project as a whole
- **Issue and pull request activity**: how active the community is
- **Outside mentions**: blog posts and social media (tracked by hand)

### Secondary metrics (need platform support)

If the Claude Code platform supports it:

- **Skill invocations**: how often each skill is actually triggered
- **Trigger matches**: which keywords are used most
- **Depth of use per session**: whether only the Quick Reference is read, or the whole guide
- **Error rate**: how often a skill fails to load or run

### Indirect metrics

- **pub.dev statistics**: how popular each package is (likes, pub points, downloads)
- **Package release frequency**: how likely breaking changes are
- **Community questions**: number of questions on Stack Overflow, Reddit, and similar sites

## Collecting the data

### Stage 1: lightweight feedback (templates written, not active)

- `.github/ISSUE_TEMPLATE/skill-usage-feedback.md`: users report which skill they used
- `.github/ISSUE_TEMPLATE/skill-request.md`: users ask for a new skill or suggest an improvement
- Labels sort the issues automatically: `feedback`, `usage-metrics`, `skill-request`

GitHub only reads issue templates from `.github/ISSUE_TEMPLATE/` at the repository root. These two are
in `flutter-cask/.github/`, so they are not offered when someone opens an issue.

### Stage 2: manual review every quarter

- Write a script that analyzes GitHub Issues (Python or Node.js)
- Count the mentions of each skill
- Collect package statistics through the pub.dev API
- Write a quarterly report

### Stage 3: platform integration (long term)

Ask the Claude Code platform for a usage statistics API:
- Anonymized skill invocation counts
- Trigger keyword statistics
- Error and success rates

## Decision criteria

The thresholds below use the pub.dev popularity score (0 to 100). pub.dev now shows download counts
instead, so choose a replacement measure before applying them.

### High priority (focus here)

- Top 20% by feedback frequency
- pub.dev popularity score > 90
- Update within 24 hours of a breaking change

### Medium priority (regular maintenance)

- Middle 50% by feedback frequency
- pub.dev popularity score 70-90
- Update within 1 week of a breaking change

### Low priority (reconsider)

- No feedback, or bottom 30%
- pub.dev popularity score < 70
- Decide whether to keep or remove it after a quarterly review

### Adding a skill

- 3 or more independent requests
- pub.dev popularity score > 85
- Complements an existing category, or justifies a new one

Work in progress is tracked in GitHub Issues, not in this document.

## Note

This framework is a starting point for decisions based on data. Adjust the metrics once real data has
been collected.
