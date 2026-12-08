# YaKlock v0.8 session checkpoint

December 8, 2026

## Completed

- [PR #14](https://github.com/bjroberson/yaklock/pull/14) added installed font selection for the time and date, a shared text color with a reset to the original green, and an optional size lock. The lock preserves the current ratio when either slider moves and stops when either size reaches its limit. The digital face remains the default, and the new preferences use the existing settings file.
- [PR #15](https://github.com/bjroberson/yaklock/pull/15) bumped the Debian package to `0.8-1`. The [v0.8 release](https://github.com/bjroberson/yaklock/releases/tag/v0.8) is published with `yaklock_0.8-1_all.deb` and `SHA256SUMS`. The tag points to `5057920`.
- [PR #16](https://github.com/bjroberson/yaklock/pull/16) updated the README download commands. The v0.8 Appearance milestone and issues [#8](https://github.com/bjroberson/yaklock/issues/8) and [#9](https://github.com/bjroberson/yaklock/issues/9) are closed.

## Validation

- The maintainer confirmed desktop UAT passed before merge and that the merged application matched the tested source.
- Local checks covered font rendering for both time and date, color on opaque and transparent backgrounds, pixel-for-pixel compatibility for the default face, proportional resizing in both directions and at the limits, and settings persistence.
- The [Debian package workflow](https://github.com/bjroberson/yaklock/actions/runs/48002403925) passed. The candidate package reported version `0.8-1`, and its executable matched the UAT-tested source byte for byte. A fresh download from the public release passed SHA-256 verification. Installation of the published package on a desktop was outside this session’s validation.

## Outstanding and repository state

- [Issue #10](https://github.com/bjroberson/yaklock/issues/10), the optional scrolling ticker, is the only open issue. It has no milestone or release commitment.
- Before this checkpoint, local `main` and `origin/main` matched at `e6aae93`, the worktree was clean, and GitHub had no open pull requests. The application and Debian packaging on `main` matched the release tag.
- v0.8 work is ready for session closure.
