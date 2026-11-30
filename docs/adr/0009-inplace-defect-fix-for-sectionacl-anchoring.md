# ADR-0009: In-Place Defect Fix for SectionACL Regex Anchoring

**Date:** 2026-11-30
**Status:** Accepted
**Deciders:** Alexander Haye, Copilot

## Context

`SectionACL.section_regex` values were evaluated with `re.match()`, which anchors only at the start of the string. An unanchored pattern like `"context1"` silently granted access to `"context12"` and `"context123"` — a security defect that let a misconfigured or overly permissive regex escalate a principal's access beyond the ACL author's intent. A second quirk compounded it: an empty `section_regex` was treated as a wildcard (falsy short-circuit in `check_acl()`), so a typo'd empty value granted access to every section instead of none.

ADR-0002 requires breaking changes to ship in a new version directory so consumer apps can migrate at their own pace. The fix to full-string matching is technically breaking for any ACL that accidentally relied on prefix matching.

## Decision

The section regex in `check_acl()` is evaluated with `re.fullmatch()`: a pattern must match the entire section name to grant access. This defect fix ships **in place in the current auth version (`v1`)** — no new version directory — establishing the precedent that security *defect* fixes are exempt from the version-split rule, which continues to govern *intended* breaking changes.

Rationale:

- The old prefix-match behavior was a defect, not an intended contract.
- Gating a security fix behind a version migration would keep the vulnerable version alive for un-migrated consumers.
- The change is reversible per-ACL: an author who deliberately wants prefix-based access can write the escape-hatch pattern `"widgets.*"`, which full-string matching still honors.

Related decisions:

- **Empty patterns fail closed.** The falsy short-circuit on `section_regex` was removed. `re.fullmatch("", section)` matches only an empty section name, so an empty pattern grants access to no non-empty section. The explicit wildcard `".*"` remains the intentional way to grant access to all sections.
- **Schema unchanged.** `SectionACL.section_regex` remains a bare `str` field; no Pydantic validator is added.
- **Composite ACL model unaffected (ADR-0003).** The fix applies to the regex matching step within `check_acl()`, which is agnostic to whether the ACL originated from the client, user, or group layer.

## Consequences

- Unanchored patterns that previously relied on prefix matching now match only the exact section name — access is tightened on upgrade with no migration
- ACLs using anchored patterns (`"^widgets$"`) or the wildcard (`".*"` / `"widgets.*"`) are unaffected
- A future config-load-time validator warning about unanchored patterns is a **separate, deferred concern** (per #63); it is not contradicted by this decision — a validator would warn on patterns that happen to be equivalent under full-string matching
- This ADR is the documented precedent that *defect* fixes may ship in place; *intended* breaking changes still follow ADR-0002
