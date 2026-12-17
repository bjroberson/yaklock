# YaKlock v0.13 session checkpoint

December 17, 2026 (UTC)

## Arch CI ownership

[PR #25](https://github.com/bjroberson/yaklock/pull/25) merged as `8ed71c6` with the same tree as approved head `e84b186`. [Issue #24](https://github.com/bjroberson/yaklock/issues/24) closed with the RCA and corrective evidence.

The [diagnostic run](https://github.com/bjroberson/yaklock/actions/runs/49959497046/job/153990965187) reproduced Git’s refusal as both root and the workspace owner. Checkout and the shell ran as root, but only checkout used the temporary HOME containing the trust entry. The mounted worktree belonged to 1001:1001 and .git belonged to 0:0.

The [post-merge run](https://github.com/bjroberson/yaklock/actions/runs/49960374073) confirmed that source/ and .git remained 0:0 on Arch while the parent stayed 1001:1001. Git ran without a trust exception. The builder owned both temporary exports (1000:1000). Debian and Arch passed build, upgrade, reinstall, installed-file, CLI and GTK checks. Combined checksum verification passed and the release job was skipped. The v0.13 tag and assets remain unchanged.

## Release

- Owner UAT passed for [PR #21](https://github.com/bjroberson/yaklock/pull/21). It added Arch packaging, kept Preferences accessible over Overlay and matched Digital date lettering to the clock face.
- The owner approved [PR #23](https://github.com/bjroberson/yaklock/pull/23). Its merge commit `c2d0c050fbe54bc0c5f5df9058902358b8fab039` matches the reviewed source tree and the public [v0.13 tag](https://github.com/bjroberson/yaklock/releases/tag/v0.13).
- [Issue #22](https://github.com/bjroberson/yaklock/issues/22) closed after public verification. See the [release notes](v0.13.md) and [installation instructions](../README.md).

## Verification

The [main workflow](https://github.com/bjroberson/yaklock/actions/runs/49954290194) built both packages from the merge commit. Each job upgraded from the v0.12 baseline at `64f94d4`, removed and reinstalled the package, inspected installed files and ran the CLI and GTK suite under Xvfb.

Fresh public downloads matched the published SHA256SUMS. Both packages reported YaKlock 0.13 and passed the rendering test. The executables, launcher files and icons matched the tagged source.

```text
03c2b85800813870bdc0b643ef95d2779aca6de3ffacb30c45f06f4165adaf29  yaklock_0.13-1_all.deb
f3643621c12da39630e130c9c4fd45a7a43a2de43f913b42be9599169d5f7d50  yaklock-0.13-1-any.pkg.tar.zst
```

## Remaining work

Native Wayland Preferences and profile tests passed on a local v0.13 build. Interactive launcher, monitor placement, login persistence and GNOME/KDE smoke tests were not repeated on the published packages.

At checkpoint time there were no open pull requests. [Issue #10](https://github.com/bjroberson/yaklock/issues/10), the optional scrolling ticker, remains open without a release commitment. This checkpoint changes documentation only.
