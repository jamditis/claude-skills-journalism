---
name: supply-chain-hardening
description: Install-time cooldowns for npm, pnpm, and bun, plus a sandboxed npm/bun pre-install scan for bypasses. Use for supply-chain attacks or npm security.
---

# Supply-chain hardening

Defends a journalism toolchain against the dominant npm-registry supply-chain attack pattern: a maintainer account or CI pipeline is compromised, a malicious version ships, and machines install it before anyone notices. Recent example: the **Mini Shai-Hulud TanStack attack (2026-05-11)** compromised 84 versions across 42 `@tanstack/*` packages and exfiltrated AWS / GCP / Vault / GitHub / SSH credentials via the `prepare` script of a `github:` optional dependency.

The defense is **layered** and intentionally simple:

1. **Install-time cooldown**, only install package versions older than N days (default 7). This is the primary defense. By the time the cooldown expires, the security community has almost always flagged a compromised version and the registry has yanked it.
2. **Sandboxed pre-install scan**, when the cooldown has to be bypassed (CVE patch, fresh dep, urgent install), run the candidate tarball through a static-analysis scan that looks for the diagnostic signatures of supply-chain malware. The scan runs inside `bwrap`/`firejail`/`unshare` so a malicious package can't escape the inspection.
3. **`--ignore-scripts` at install**, lifecycle scripts (`preinstall`, `install`, `postinstall`, `prepare`) are the most common way a payload runs. Skip them on every cooldown-bypass install.

The cooldown alone would have blocked the Mini Shai-Hulud TanStack attack: none of those versions was close to seven days old when the attack was reported.

## Configure the cooldown

Checked on 2026-12-29 with npm 12.2.3, pnpm 12.31.0, and bun 1.5.0:

| Manager | File | Key | Units | Default | Exclusion key |
|---|---|---|---|---|---|
| npm 11.10+ | `~/.npmrc` or project `.npmrc` | `min-release-age` | days | off | `min-release-age-exclude[]` (names or globs, npm 11.17+) |
| pnpm 11+ | `pnpm-workspace.yaml` | `minimumReleaseAge` | minutes | 1440 (1 day) | `minimumReleaseAgeExclude` (names, patterns, or exact versions) |
| bun 1.3+ | `~/.bunfig.toml` or project `bunfig.toml` | `[install] minimumReleaseAge` | seconds | off | `minimumReleaseAgeExcludes` (names or exact versions) |

The units differ. A 7-day cooldown is `7` in npm, `10080` in pnpm, and `604800` in bun.

```ini
# ~/.npmrc
min-release-age=7
```

```yaml
# pnpm-workspace.yaml
minimumReleaseAge: 10080
```

```toml
# ~/.bunfig.toml
[install]
minimumReleaseAge = 604800  # 7 days
minimumReleaseAgeExcludes = []
```

When you set the pnpm key yourself, pnpm also turns on `minimumReleaseAgeStrict`, so an install fails instead of falling back to a newer version. The 1-day default is not strict.

**Check the npm version, not the config value.** npm older than 11.10 ignores the key, but `npm config get min-release-age` still prints `7`. Run `npm --version`. To see the block work, try a dry run of a version published in the last week; npm must refuse it with `ETARGET`:

```bash
npm install <pkg>@<version-published-this-week> --dry-run
```

Exclude only packages you publish yourself, and own that scope on the public registry.

## Keep install scripts off by default

- **npm 12** blocks dependency install scripts until you approve them. It also refuses git and remote-tarball dependencies (`allow-git` and `allow-remote` default to `none`). Review with `npm install-scripts ls`, approve one with `npm install-scripts approve <pkg>`, then run `npm rebuild <pkg>`.
- **npm 11 and older** run them. Set `ignore-scripts=true` in `.npmrc`, or upgrade.
- **pnpm** blocks them unless `allowBuilds` in `pnpm-workspace.yaml` names the package.
- **bun** runs them only for packages in `trustedDependencies` and for its built-in list of popular packages. Review the blocked ones with `bun pm untrusted`.

## Per-command bypass

When the cooldown blocks an install you actually want:

```bash
npm install <pkg>@<version> --min-release-age=0 --ignore-scripts
pnpm add    <pkg>@<version> --config.minimumReleaseAge=0 --ignore-scripts
bun add     <pkg>@<version> --minimum-release-age=0 --ignore-scripts
```

pnpm checks the lockfile against the cooldown on later installs too. After a one-time bypass, `pnpm install` still fails until the version is old enough. Add the exact version (`'<pkg>@<version>'`) to `minimumReleaseAgeExclude`, and remove it later.

**Always pair the bypass with `--ignore-scripts`.** Lifecycle scripts are the most common payload path in supply-chain malware (Mini Shai-Hulud, ua-parser-js, and coa all used one). Native modules that legitimately need postinstall can have the script run manually after a human-readable review:

```bash
(cd node_modules/<pkg> && cat package.json | jq .scripts) # eyeball it
(cd node_modules/<pkg> && npm run postinstall)            # run if it checks out
```

## When to scan before bypassing

The scan is for the dangerous moment: you've decided to bypass the cooldown and need a sanity check. The security-toolkit plugin has a reference script, `scripts/hotpatch.example.sh`, for npm and bun. It is at the plugin root, not in this skill's folder, so a copy of the skill alone does not include it. It uses `bwrap` on Linux and `sandbox-exec` on macOS, and warns if it has to extract without a sandbox.

Static checks the scan should perform (each backed by a real attack):

| Check | Diagnostic of | Severity |
|---|---|---|
| `optionalDependencies` / `dependencies` that do not come from the registry (`github:`, `git+`, `owner/repo`, tarball URLs) | Mini Shai-Hulud (delivered payload via `github:tanstack/router#<sha>` ref) | RED |
| Large JS file at package root not referenced by `main`/`module`/`exports`/`bin`/`files` | Planted payload pattern (`router_init.js` in Mini Shai-Hulud) | RED |
| Unpacked size >3x the prior stable version | Bulk payload smuggling | RED |
| `fileCount` delta of 1–4 paired with >2x size jump | Single planted file | RED |
| `preinstall`/`install`/`postinstall`/`prepare` scripts present | Lifecycle-script attack vector (ua-parser-js, coa, etc.) | YELLOW |
| JS files referencing `.ssh/`, `.aws/`, `.npmrc`, `GITHUB_TOKEN`, `AWS_SECRET`, kube config | Credential exfiltration | YELLOW |
| Version flagged `deprecated` in npm registry with "security"/"compromised"/"malicious" wording | Maintainer/registry yank | RED |
| OSV.dev returns known vulnerabilities for `<pkg>@<version>` | Disclosed CVE | RED (severity-dependent) |

**Why prerelease versions are skipped from the size-delta baseline:** dev/beta/rc versions have wildly different sizes than stable releases and produce false positives.

## What the cooldown does *not* catch

Be honest about the limits with whoever you're configuring this for:

- **A compromise that stays undetected for longer than the cooldown.** It is rare but possible. The scan can catch known patterns, not a new one.
- **Transitive deps**. A clean `<pkg>` you install can pull in a compromised transitive. Defenses: scan against the *resolved* tree (`npm audit`, `osv-scanner`), and keep the cooldown active globally so transitive resolution also waits.
- **`npm ci`** and `bun install` against an existing lockfile. The cooldown applies during *resolution*, not installation of already-pinned versions. If your lockfile pins a compromised version, they will install it. (pnpm does check lockfile entries.) Mitigation: scan lockfiles in CI with `osv-scanner scan -L package-lock.json`.
- **Pre-existing compromised packages in `node_modules`**. Hardening protects future installs, not past ones. Audit existing deps separately (`npm audit`, `osv-scanner`, manual review of recently-published deps in your tree).

## Quick-start workflow for a new machine

1. Verify npm is 11.10 or later, and preferably 12: `npm --version`. To upgrade, run `npm install -g npm@latest` (npm 12 needs Node 22.22.2+, 24.15+, or 26+).
2. Write the config for each manager you use, from the section above.
3. Prove the block with the dry run above. Do not rely on `npm config get`.
4. If you installed the plugin, copy `scripts/hotpatch.example.sh` and `test-fixtures/fake-mini-shai.tgz` to a user-owned tools directory as `scripts/hotpatch.sh` and `test-fixtures/`. Run `scripts/hotpatch.sh --self-test` to confirm the heuristics fire.
5. Document the bypass workflow somewhere your team will find it. The whole skill assumes the bypass is *rare* and *reviewed*, not the default.

## Threat model: what this defends and what it doesn't

| Defends against | Doesn't defend against |
|---|---|
| Maintainer account compromise (npm token theft) | Targeted attack tailored to wait through the cooldown |
| CI/CD pipeline hijack (Mini Shai-Hulud, valid OIDC tokens, SLSA-attested malice) | Compromise of a transitive dep already pinned in a lockfile |
| Typosquatting (lookalike package names), when paired with lockfile review | Malicious code in your own dev dependencies that you authored |
| Postinstall payload execution (cooldown + `--ignore-scripts` = belt and suspenders) | Runtime supply-chain attacks (e.g., dynamic loading of bad code from a CDN) |
| Drive-by `npm install` of a brand-new transitive | Compromise of the registry itself (very rare; out of scope) |

## Further reading

- Original Mini Shai-Hulud StepSecurity analysis (TanStack attack, 2026-05-11): <https://www.stepsecurity.io/blog/mini-shai-hulud-is-back-a-self-spreading-supply-chain-attack-hits-the-npm-ecosystem>
- npm `min-release-age` config: <https://docs.npmjs.com/cli/v12/using-npm/config>
- pnpm supply-chain settings: <https://pnpm.io/supply-chain-security>
- bun `minimumReleaseAge` config: <https://bun.com/docs/runtime/bunfig>
- OSV.dev API (free, unauth): <https://osv.dev/docs/#tag/api>
- Earlier Shai-Hulud worm context: <https://github.com/advisories?query=shai-hulud>
