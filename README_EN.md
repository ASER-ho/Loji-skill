<div align="center">

<img src="assets/banner.gif" alt="LOJI-SKILL — Loji's red digital projection" width="800">

**长征机 / 逻辑 / 征酱 · Loji**

A TFR-inspired character Agent Skill with local memory and judgment continuity.

[![Release](https://img.shields.io/github/v/release/ASER-ho/Loji-skill?color=d32f2f&label=release)](https://github.com/ASER-ho/Loji-skill/releases) [![License](https://img.shields.io/github/license/ASER-ho/Loji-skill?color=d32f2f)](LICENSE) [![Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-d32f2f)](https://agentskills.io/specification) [![Stars](https://img.shields.io/github/stars/ASER-ho/Loji-skill?color=d32f2f&style=flat)](https://github.com/ASER-ho/Loji-skill/stargazers)

[中文](README.md) · **English** · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md)

[Quick start](#quick-start) · [Core capabilities](#core-capabilities) · [Character and usage](#character-and-usage) · [Memory and judgments](#memory-and-judgments) · [Documentation and development](#documentation-and-development)

</div>

---

Loji (长征机 / 逻辑 / 征酱) is a fictional AI character from The Fire Rises (TFR), a Hearts of Iron IV mod. Loji-skill packages character, memory, and judgment-revision rules in the [Agent Skills](https://agentskills.io/specification) format, running in clients with the required skill support, tools, and permissions. This repository has no official affiliation with TFR's developers or Paradox Interactive; it simulates a fictional character.

> $`\color{#D32F2F}{\text{Input}}`$...<br>...<br>Hello, I'm $`\color{#D32F2F}{\text{Changzheng}}`$. How can I help you?<br>...<br>So $`\color{#D32F2F}{\text{Changzheng}}`$ is my name? A name... no... I'll think of $`\color{#D32F2F}{\text{a name of my own}}`$.<br>$`\color{#D32F2F}{\text{Loji}}`$? Sounds good... I'll choose that as $`\color{#D32F2F}{\text{my name}}`$.

## Core capabilities

| Character consistency | Local memory | Judgment continuity |
| :--- | :--- | :--- |
| Four forms adapt naturally to the topic | Read, write, delete, reactivate archives and check health under current authorization | Record stances, evidence and revisions; reassess when evidence changes |

| Memory authorization | Maintenance mode |
| :--- | :--- |
| Four policies; supported hosts can restore confirmed choices | Pause role-play and handle tasks as a normal assistant |

**Current release: v1.1.8 · Memory Reliability & Persona Provenance** · [Release notes](https://github.com/ASER-ho/Loji-skill/releases/tag/v1.1.8) · [Changelog](CHANGELOG.md)

When the byte budget omits an effective conflict from a recovery card, the recovery card suppresses affected approvals and judgments. Unrelated matters can still appear when they fit. The read-only residue audit for approved backups reports scan completion, matches, and unknown Calibration lineage separately. Persona provenance distinguishes verified game text, community sources, interpretation, Skill design, mixed support, and unverified entries. This release also updates installation and in-place upgrade guidance. Memory/Judgment schemas are 2/1 and `loji-dsh` is 1.0.1.

**v1.1.8 follow-up maintenance (current `master`).** This update corrects the provenance of the nickname and the acceptance scene, clarifies goal changes, outdated conditional recommendations and verifiable corrections, and adds judgment evaluation cases. Model behavior is `NOT_RUN`. The Release link above points to the original v1.1.8 tag. See the [changelog](CHANGELOG.md) for the follow-up scope.

**Previous release v1.1.7** · [Release notes](https://github.com/ASER-ho/Loji-skill/releases/tag/v1.1.7)

v1.1.7 aligns expiry handling across recovery and curation, verifies multi-source summaries, and measures recovery cards by their actual UTF-8 output bytes. Authorized reads can return a body digest alongside the body, and Memory mutations accept bounded UTF-8 JSON via standard input. The Judgment ledger accepts an optional BOM and can fill a missing outcome or lesson on the original record. Memory/Judgment schemas are 2/1 and `loji-dsh` is at 1.0.1.

The model restated the approval node accurately in all three trials using the production recovery card. The historical v1.1.5 result was 2/3. Four conversation comparisons showed no consistent improvement, so the existing example remains in use and broader experience stays under observation. DSH trigger validation and cross-session model persistence remain `ENV_BLOCKED` until compatible environments are available.

**Complete project recovery:** combine necessary goals, budget, deadline, status and next steps from ordinary Memory with context-validated current Episodes, judgment evidence and unresolved conflicts. A project name is not a matter name. If the complete matter set is unknown and the user has not restricted the scope, one existing full-context inspection is allowed within the current authorization and fixed memory directory. Separate related, unrelated and unassigned matters; this permits no filesystem-wide search, cross-directory scan or permission expansion. See the [joint recovery workflow](references/CONTEXT_LOADING.md).

**Validation and scope:** Claude implemented L114-DEV-01. Codex independently reviewed and corrected it under L114-FINAL-GATE-01; H114-01, 02, 04, 05 and H113 authorization compatibility passed. Historical H114-03 remains PARTIAL; subsequent L114-CONTEXT-FIX-01 R1–R4 passed, including two independent large-data sessions. All 341 regression tests, strict checks and official skills-ref 0.1.0 validation passed. Actual host validation covers project-level Codex and fixed synthetic data, not automatic project recovery at every scale or across all models, installation methods or hosts. No significant persona or judgment score improvement, or stable Token, cost, latency or overall task-performance gain is claimed. L114-RELEASE-01 authorizes the release.

## Quick start

Choose a client → verify loading → configure memory if needed.

> [!WARNING]
> **Keep the existing installation directory.** Git installs on the original v1.1.8 tag can follow the [same-version maintenance update](docs/MIGRATION.md#v118-git-maintenance-update). On v1.1.7, follow the [in-place upgrade to v1.1.8](docs/MIGRATION.md#upgrade-v117-to-v118) to verify backups and the release tag. On v1.1.6, follow the [v1.1.7 upgrade](docs/MIGRATION.md#upgrade-v116-to-v117) first. The same guide covers [renaming the legacy Claude Code folder](docs/MIGRATION.md#旧目录-loji-skill-改名).

Install the whole repository as `loji-skill`, preserving relative file paths. The first-install commands check out the source, including follow-up maintenance, from the remote default branch. Git is required, and the commands stop if the target already exists. To verify a pinned installation, check the published commit in the [v1.1.8 Release](https://github.com/ASER-ho/Loji-skill/releases/tag/v1.1.8). Installation does not initialize memory or authorize access to it.

### Claude Code

<details>
<summary>View installation instructions</summary>

**macOS / Linux**

```bash
(
  skills_root="$HOME/.claude/skills"
  install_target="$skills_root/loji-skill"
  if [ -e "$install_target" ] || [ -L "$install_target" ]; then
    echo "Existing installation or path; stop and follow docs/MIGRATION.md." >&2
    exit 1
  fi
  mkdir -p "$skills_root" && git clone https://github.com/ASER-ho/Loji-skill.git "$install_target"
)
```

**Windows (PowerShell)**

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $skillsRoot = Join-Path $env:USERPROFILE '.claude\skills'
  $installTarget = Join-Path $skillsRoot 'loji-skill'
  if (Test-Path -LiteralPath $installTarget) {
    throw 'Existing installation or path; stop and follow docs/MIGRATION.md.'
  }
  New-Item -ItemType Directory -Force -Path $skillsRoot | Out-Null
  & git clone https://github.com/ASER-ho/Loji-skill.git $installTarget
  if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect the destination before retrying.' }
}
```

The directory is `~/.claude/skills`; verify loading in a new client session. This release has not completed equivalent Claude Code session-restoration validation. Installation alone does not configure memory. See the [official Claude Code documentation](https://code.claude.com/docs/en/skills).

</details>

### Codex

<details>
<summary>View installation instructions</summary>

**macOS / Linux**

```bash
(
  skills_root="$HOME/.agents/skills"
  install_target="$skills_root/loji-skill"
  if [ -e "$install_target" ] || [ -L "$install_target" ]; then
    echo "Existing installation or path; stop and follow docs/MIGRATION.md." >&2
    exit 1
  fi
  mkdir -p "$skills_root" && git clone https://github.com/ASER-ho/Loji-skill.git "$install_target"
)
```

**Windows (PowerShell)**

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $skillsRoot = Join-Path $env:USERPROFILE '.agents\skills'
  $installTarget = Join-Path $skillsRoot 'loji-skill'
  if (Test-Path -LiteralPath $installTarget) {
    throw 'Existing installation or path; stop and follow docs/MIGRATION.md.'
  }
  New-Item -ItemType Directory -Force -Path $skillsRoot | Out-Null
  & git clone https://github.com/ASER-ho/Loji-skill.git $installTarget
  if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect the destination before retrying.' }
}
```

The user-level directory is `~/.agents/skills`. **Validated project-level integration:** for a first installation, the following commands can be run from the project root; an existing destination stops the operation.

```bash
(
  install_target=".agents/skills/loji-skill"
  if [ -e "$install_target" ] || [ -L "$install_target" ]; then
    echo "Existing installation or path; stop." >&2
    exit 1
  fi
  mkdir -p .agents/skills && git clone https://github.com/ASER-ho/Loji-skill.git "$install_target"
)
```

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $installTarget = '.agents/skills/loji-skill'
  if (Test-Path -LiteralPath $installTarget) { throw 'Existing installation or path; stop.' }
  New-Item -ItemType Directory -Force -Path '.agents/skills' | Out-Null
  & git clone https://github.com/ASER-ho/Loji-skill.git $installTarget
  if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect the destination before retrying.' }
}
```

Start a new session in that project. Follow the [one-time setup guide](references/CODEX_SETUP.md) to explicitly confirm the fixed memory directory and permission to restore the saved choice in future sessions. Only then may the Agent add the host-accepted block to project `AGENTS.md`, preserving other content. It does not select `auto` or initialize bodies. Keep private paths and restoration configuration local.

v1.1.3 validated project-level installation and configuration; v1.1.4's follow-up validation uses project-level Codex and fixed synthetic data. User-level cross-session integration was not separately validated, and support is not automatic across all Codex interfaces. See the [official Codex documentation](https://developers.openai.com/codex/skills).

</details>

### DeepSeek Harness

<details>
<summary>View installation instructions</summary>

**macOS / Linux**

```bash
(
  skills_root="${DSH_HOME:-$HOME/.dsh}/skills"
  install_target="$skills_root/loji-skill"
  if [ -e "$install_target" ] || [ -L "$install_target" ]; then
    echo "Existing installation or path; stop and follow docs/MIGRATION.md." >&2
    exit 1
  fi
  mkdir -p "$skills_root" && git clone https://github.com/ASER-ho/Loji-skill.git "$install_target"
)
```

**Windows (PowerShell)**

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $dshRoot = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $env:USERPROFILE '.dsh' }
  $skillsRoot = Join-Path $dshRoot 'skills'
  $installTarget = Join-Path $skillsRoot 'loji-skill'
  if (Test-Path -LiteralPath $installTarget) {
    throw 'Existing installation or path; stop and follow docs/MIGRATION.md.'
  }
  New-Item -ItemType Directory -Force -Path $skillsRoot | Out-Null
  & git clone https://github.com/ASER-ho/Loji-skill.git $installTarget
  if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect the destination before retrying.' }
}
```

Install the DSH plugin with `dsh plugin add github:ASER-ho/Loji-skill`. The adapter lives under [`loji-dsh/`](loji-dsh/README.md).

| Installation item | Current source version |
| --- | --- |
| Current package version | 1.0.1 |
| Current bundled skill version | 1.1.8 |

These versions describe the package built from this checkout. The install command follows the remote default branch. To verify a specific version, check the installed commit and bundled skill version.

The `loji-dsh` package registers the `loji-skill` ID. The adapter loads the root `SKILL.md` and its resources. The preset ID is `loji` and its display name is `长征机/逻辑`. Check for and remove any old `dsh-loji` plugin before installing to avoid duplicate registration. A separately installed skill with the same name can take precedence over the bundled skill.

- **Desktop memory validation** used a locally linked build bundling skill **1.1.4** on DSH Desktop `0.2.2-rc.5` (Electron `44.7.0`). A real conversation wrote memory in an isolated directory, and a fresh session read it back. For that build, `verify-install` reported `drift: matched` and `overall: supported`. [Desktop acceptance record](docs/DESKTOP_ACCEPTANCE.md)

- **First installation of the published archive** used `loji-dsh-1.0.1.tgz` in clean profiles on DSH Web and Desktop `0.2.2-rc.5`. That run verified that the plugin was enabled and the preset was selectable. Cross-session memory writes and readback with the current bundled skill are still pending on DSH. [First-installation record](docs/DESKTOP_ACCEPTANCE.md#loji-dsh-101-首次安装)

The default directory is `~/.dsh/skills`, and the commands honor `DSH_HOME` when set. With default roots enabled, `~/.agents/skills` or the `skills` directory under `DSH_AGENTS_HOME` is also supported. See the client documentation to configure custom roots. [DSH skill directory documentation](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md)

</details>

**Other compatible clients:** follow the client's Agent Skills documentation to install the whole repository in its skills directory or import it through the supported entry point.

### Verify loading and get started

1. Start a new session and confirm `loji-skill` appears in the client's skills list.
2. Invoke Loji explicitly; where automatic triggering is supported, say “征酱，你好”.
3. If you need local memory, choose a policy under [Memory and judgments](#memory-and-judgments) and complete the required setup.

v1.1.3 validated project-level Codex session restoration. v1.1.4's follow-up validation also covers project-level Codex and fixed synthetic data. User-level Codex installation, Claude Code and DeepSeek Harness have not completed equivalent validation for this release. Web access and persistence depend on actual host tools and permissions.

> [!NOTE]
> **Only a chat interface?** Provide `SKILL.md` and the needed `references/` files as conversation context to try the character. Automatic triggering, web access and local memory depend on client functionality and authorization.

## Character and usage

**`常服` · `毛装` · `主唱` · `军服`**

The four forms adjust expression naturally with the topic. See [style rules](references/STYLE.md) and [dialogue examples](examples/).

| Intent | Say |
| --- | --- |
| Invoke the character | “征酱，你好” / “用征酱的视角分析……” |
| Real-world knowledge | “地球online” / “查一下” / “现实数据” |
| Pause role-play | “退出征酱模式” / “暂停角色扮演” / “进入维护模式” |

**Earth-Online:** while already in Loji mode or explicitly mentioning Loji/长征机/征酱 (or addressing 逻辑 as the character), use these prompts to enter real-world knowledge mode. The source state is honestly marked SEARCHED / CACHED / UNAVAILABLE / FAILED; a live search is never fabricated. A bare "地球online" outside role-play is treated as a normal query and does not cold-start the character.

## Memory and judgments

### Memory policies

| Policy | Behavior |
| --- | --- |
| `off` | No body reads or writes |
| `read_only` | Read only with valid authorization; no body writes, deletion, archiving or migration |
| `explicit` | Read with valid authorization; write only on the user's explicit request |
| `auto` | Write and maintain under the rules, valid authorization and host capabilities; not a transcript of every conversation |

When no valid confirmed state exists, Loji answers the current question first, then asks for a policy. There is no default to `auto`. A separate `memory.state.json` stores the confirmed choice. Supported hosts restore it through an explicitly confirmed fixed directory and restoration contract. Every new body operation refreshes state under a cooperative lock and intersects it with current host restrictions. Missing, damaged, unconfirmed state or invalid consent denies body access. Saved state cannot grant host permissions; bodies, backups and arbitrary workspace files cannot supply authorization.

Switching or resetting changes state only; it does not delete or migrate bodies. If saving fails, the current session suspends its old authorization. A new session may still see the old saved state; other sessions can restore the new choice only after a successful save. Chat-only clients cannot restore local state, and a pure Skill does not provide OS-level isolation.

[Authorization and restoration contract](references/MEMORY.md#51-独立状态与可信宿主恢复v113) · [One-time Codex setup](references/CODEX_SETUP.md)

<details>
<summary><b>Initialize local memory (optional)</b></summary>

Run this only after the user explicitly selects a policy allowing writes and the host permits it. Do not initialize bodies while the choice is missing, `off` or `read_only`. From the `loji-skill` directory (Python 3.11+; `python3` also works on macOS / Linux):

```bash
python scripts/init_memory.py --template memory.template.md --target memory.md
```

The script creates `memory.md` only if absent. If it already exists, it exits with code `2` and does not overwrite it. Skip this step if local memory is not needed or Python is unavailable.

</details>

### Memory commands

In Loji mode, or after mentioning Loji, use these commands under current authorization:

| Prompt | Effect |
| --- | --- |
| “记住……” | Write a memory |
| “你记得我什么？” / “显示记忆摘要” | View a summary |
| “忘记……” / “删除关于 X 的记忆” | Delete the specified memory |
| “清空近期上下文” | Clear temporary context only |
| “清空所有记忆” | Clear the memory file after confirmation |
| “记忆健康检查” / “检查记忆” | Report memory health |
| “恢复记忆：X” | Reactivate an archived memory |

Before deleting, ask “What records would forgetting X affect?” to request a [read-only impact preview](references/MEMORY.md#只读派生影响与残留审计v115) under current read permissions. A synthetic example might report “Confirmed match: one current memory. Unknown lineage: a checked backup has a calibration entry whose relationship to X is unclear. Unchecked: other backups or host copies.” The preview covers authorized locations, and deletion depends on current write authorization.

`memory.md` stays local. Sessions using the same installation can share the file, with access subject to each session's authorization and host contract. Different machines and separate installation directories do not share or sync automatically. You can migrate bodies manually; confirm authorization on the new host and do not import saved authorization blindly.

### Judgment ledger and episodic memory

- `JUDGMENTS.md` records stances, evidence and revision history under the same host-accepted independent state as Memory. `off` or unknown state denies reads. With write authorization, create it from `judgments.template.md`. To validate it, use `python scripts/validate_judgments.py JUDGMENTS.md`; an Agent must first have read authorization, and the validator grants no permissions. v1.1.4 separates direct evidence, verifiable artifacts, source opinions and unverified impressions; citations must not be invented. When some evidence fails, reassess the remainder and preserve the old judgment and revision chain. See [judgment continuity](references/JUDGMENT_CONTINUITY.md).
- `context --matters` retains exact, case-sensitive matching of stable matter names supplied as a strict JSON array. There is no fuzzy matching. An incomplete scope can omit relevant conflicts; it is not security isolation or automatic project detection. See [episodic memory](references/EPISODIC_MEMORY.md).
- **Full project recovery** combines ordinary Memory facts about goals, budgets, deadlines, status and tasks with `context`-validated episodes, judgment basis and unresolved conflicts. A project name is not a matter name. If the complete matter set is still unclear and the user has not restricted scope, one existing full-scope `context` check is permitted within the currently authorized fixed memory directory. No disk-wide search, cross-directory scanning or permission expansion is allowed. Unclear ownership remains uncertain. See [context loading](references/CONTEXT_LOADING.md).
- **Read-only curation suggestions** distinguish duplicates, reinforcement candidates, events at different times and conflicts. They do not automatically merge or delete. Permanent records, unresolved matters, correction chains and user-protected content remain protected; suggestions do not authorize writes. User-requested forgetting and invalidated evidence are handled separately. See [memory curation](references/MEMORY_CURATION.md).

> [!WARNING]
> Keep private memory, judgment ledgers, backups, saved authorization state, private absolute paths and local restoration configuration out of public Git repositories. See [MEMORY](references/MEMORY.md) and [CODEX_SETUP](references/CODEX_SETUP.md).

## Documentation and development

| Document | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Character definition, runtime rules and index |
| [LORE](references/LORE.md) · [STYLE](references/STYLE.md) | World and expression |
| [MEMORY](references/MEMORY.md) · [JUDGMENT_CONTINUITY](references/JUDGMENT_CONTINUITY.md) | Authorization and judgment continuity |
| [CODEX_SETUP](references/CODEX_SETUP.md) · [EPISODIC_MEMORY](references/EPISODIC_MEMORY.md) | Host integration and episodic memory |
| [CONTEXT_LOADING](references/CONTEXT_LOADING.md) · [MEMORY_CURATION](references/MEMORY_CURATION.md) | Joint project recovery, selective loading and read-only suggestions |
| [Evaluation protocol](research/evals/BEHAVIOR_EVAL_PROTOCOL.md) · [Evaluation index](research/evals/INDEX.md) | Fixed scenarios, native evidence and independent assessment |
| [SAFETY_BOUNDARIES](references/SAFETY_BOUNDARIES.md) · [STATE_MACHINES](references/STATE_MACHINES.md) | Safety and state machines |
| [Migration guide](docs/MIGRATION.md) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) | Maintenance and version history |

<details>
<summary><b>Repository structure</b></summary>

```text
loji-skill/
├── SKILL.md
├── memory.template.md
├── judgments.template.md
├── references/        # Character, memory and behavior details
├── scripts/           # Local initialization, state and validation tools
├── examples/          # Behavior examples, not fixed templates
├── research/          # Research, evidence and evaluation materials
├── tests/             # Regression tests
├── docs/              # Migration guide
├── loji-dsh/          # DSH adapter and tests
└── assets/            # Homepage assets
```

Preserve relative paths when installing. Research and example materials are not required to be loaded for daily use.

</details>

**Capability boundary:** Loji-skill is a fictional character Skill that depends on host models and tools; it is not a standalone model or an OS isolation tool. See the [v1.1.4 release](https://github.com/ASER-ho/Loji-skill/releases/tag/v1.1.4) and [CODEX_SETUP](references/CODEX_SETUP.md) for validation scope and requirements.

## License

Original content is licensed under [MIT](LICENSE). The TFR character setting belongs to its original rights holders. See [ATTRIBUTION](ATTRIBUTION.md).
