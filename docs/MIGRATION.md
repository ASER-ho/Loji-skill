# 安装升级与旧目录改名

[← 返回 README](../README.md) · [English README](../README_EN.md)

## v1.1.8 Git maintenance update

已经从原 v1.1.8 Tag 安装的用户，可以保留原目录，从 `master` 取得同版本维护。原 Tag 对应 `9d02545093cf4185e865570837ca791044c2c74e`，第一轮维护对应 `5570d9750984273258f4f425b6f2b85b80151f68`。两者都显示 v1.1.8。若希望保留正式发布快照，继续使用原 Tag。通过 DSH 插件管理器安装的用户请使用宿主的更新流程。

1. 暂停使用该安装的会话，在仓库外的受保护位置备份现有 Memory、Judgment、授权状态和项目接入配置，逐个核对备份与源文件的 SHA-256。记录更新前确实不存在的文件，便于更新后核对。
2. 确认 `git status --short --untracked-files=no` 无输出、`git remote get-url origin` 指向 `ASER-ho/Loji-skill`，并记录 `git rev-parse HEAD` 的完整 SHA。
3. 执行 `git fetch origin master`，从 [GitHub master](https://github.com/ASER-ho/Loji-skill/commits/master/) 确认要安装的维护提交与完整 SHA。用 `git merge-base --is-ancestor <verified-sha> origin/master` 核对目标确实在已获取的主线上。
4. 在原目录执行 `git switch --detach --no-overwrite-ignore <verified-sha>`，再用 `git rev-parse HEAD` 确认提交。复核四类文件的哈希及原本不存在的文件。遇到错误或差异时暂停使用该安装，保留备份并核查原因。

这是 Git 源码的同版本更新。Memory / Judgment Schema 仍为 2 / 1。若换用新宿主，按[接入指南](../references/CODEX_SETUP.md)另行确认授权。

English summary. If you installed the original v1.1.8 tag, keep the existing directory and use the steps above to select a verified maintenance commit from GitHub master. The original tag and the maintained checkout both report v1.1.8. Pause active sessions, verify backup hashes and the Git remote, and record the full current commit. Fetch master, verify the target commit is on it, then switch to that exact commit with `--no-overwrite-ignore`. Recheck HEAD and the four local file states, including any files that were already absent. Keep the original tag if you want the release snapshot. Use the host's update procedure for package-managed DSH installs.

## Upgrade v1.1.7 to v1.1.8

以下步骤适用于正式 v1.1.7 的 Git 安装，在原安装目录更新。DSH 插件管理器使用宿主的更新流程。

1. 暂停使用该安装的会话，在仓库外的受保护位置备份现有 Memory、Judgment、授权状态和项目接入配置。逐个核对源文件与备份的 SHA-256。文件缺失、无法读取或哈希不符时立即停止并核查。
2. 确认 `git status --short --untracked-files=no` 无输出，`git remote get-url origin` 指向 `ASER-ho/Loji-skill`，`git rev-parse HEAD` 为正式 v1.1.7 的 `45a4197311346098d0f08ba59908b2ea234bdcd8`。任一检查失败或结果不符时立即停止。
3. 获取正式标签，将解引用后的完整 SHA 与 [v1.1.8 Release](https://github.com/ASER-ho/Loji-skill/releases/tag/v1.1.8) 的交付提交逐字核对。命令失败或结果不符时立即停止。

   ```text
   git fetch origin tag v1.1.8
   git rev-parse "v1.1.8^{commit}"
   ```

4. 切换到已核对的标签。确认 HEAD 与 Release 的交付提交一致，并逐个核对四类私有文件与备份的 SHA-256。切换失败或哈希不符时立即停止，保留备份。

   ```text
   git switch --detach --no-overwrite-ignore v1.1.8
   git rev-parse HEAD
   ```

切换仅更新跟踪文件。现有私有文件的原始字节、Schema 和保存的授权状态应保持一致。新宿主的接入许可按 [接入指南](../references/CODEX_SETUP.md) 重新确认。

English summary: Pause sessions that use this installation. Back up the four private files outside the repository and verify each SHA-256. Verify the configured remote, a clean tracked checkout, and the official v1.1.7 HEAD. Fetch the v1.1.8 tag and compare its peeled commit with the full SHA in the GitHub Release. Switch to that tag with `--no-overwrite-ignore`, then recheck HEAD and the four private file hashes. Stop on any error or mismatch. Confirm authorization separately for a new host.

## Upgrade v1.1.6 to v1.1.7

适用于 README 的 Git 安装，在原安装仓库内更新。DSH 插件管理器安装使用宿主的更新流程。若还使用 Claude Code 的旧大写目录，目录改名是下节的独立操作。

1. 暂停正在使用此安装的会话。从已确认的本地目录备份现有 `memory.md`、`JUDGMENTS.md`、`memory.state.json` 和接入配置。备份放在仓库外的受保护位置，逐个比较源文件和备份的 SHA-256。缺失、无法读取、有不明变更或哈希不符时，先核对相应文件再继续。新宿主的接入授权按 [接入指南](../references/CODEX_SETUP.md) 重新确认。
2. 在原安装仓库根目录执行以下检查。第一条应无输出，第二条应指向 `ASER-ho/Loji-skill`，第三条应为正式 v1.1.6 提交 `3b6ec2d84a3baf3e7ef61151f5103b20b1950dda`。如任一命令失败或结果不符，停止并检查本地安装。

   ```text
   git status --short --untracked-files=no
   git remote get-url origin
   git rev-parse HEAD
   ```

3. 获取正式标签并核对解析后的提交。失败或结果并非 `45a4197311346098d0f08ba59908b2ea234bdcd8` 时停止。

   ```text
   git fetch origin tag v1.1.7
   git rev-parse "v1.1.7^{commit}"
   ```

4. 切换到已核对标签，然后再次核对 HEAD 和私人文件的 SHA-256。仓库会停在固定标签的 detached HEAD，`--no-overwrite-ignore` 遇到与新版本跟踪文件同名的忽略文件时中止切换。此步骤只更新发行文件，既有 Memory Schema 和授权状态按原字节保留，正文迁移与重新授权分别按各自的明确操作办理。发生错误或哈希异常时，保留备份，停止并核查。

   ```text
   git switch --detach --no-overwrite-ignore v1.1.7
   git rev-parse HEAD
   ```

English summary: These commands apply to an existing Git installation. Keep the original directory, verify private backups outside it, and check the official v1.1.6 and v1.1.7 commit IDs before switching. Recheck the original private files against the backup hashes after updating. A tag switch leaves the memory schema and saved authorization unchanged. Set up authorization separately if you change hosts.

## 旧目录 `Loji-skill` 改名

以下步骤仅适用于 Claude Code 的旧安装目录 `~/.claude/skills/Loji-skill`。

> [!NOTE]
> 本指南是旧目录改名与 `memory.md` 备份流程，不是 v1.1.3 / v1.1.4 私人状态迁移工具。此脚本仅自动备份并校验 `memory.md`，其中包含的事件记忆随正文备份。若存在 `JUDGMENTS.md`、`memory.state.json` 及其备份或本地接入配置，必须先另外完成受保护的备份与哈希核对，再执行目录改名；这些私人文件不得上传或提交。新安装不直接导入旧授权状态。新宿主的记忆恢复许可按 [接入指南](../references/CODEX_SETUP.md) 重新确认。

如果已经安装过旧版本，不要直接重新 clone 覆盖。以下步骤按顺序执行；任何一步失败都停止，不移动原目录。

## macOS / Linux

```bash
OLD="$HOME/.claude/skills/Loji-skill"
NEW="$HOME/.claude/skills/loji-skill"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$HOME/loji-memory-backup-$STAMP"

hash_file() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    echo "no sha256 tool" >&2
    return 1
  fi
}

# 1. 每次使用唯一备份目录；已存在则停止，不覆盖旧备份
mkdir "$BACKUP" || { echo "backup directory exists; stop"; exit 1; }
chmod 700 "$BACKUP" 2>/dev/null || true

# 2. 复制并校验；失败或哈希不一致必须停止
if [ -f "$OLD/memory.md" ]; then
  cp -p "$OLD/memory.md" "$BACKUP/memory.md" || { echo "backup copy failed; stop"; exit 1; }
  SRC_HASH="$(hash_file "$OLD/memory.md")" || exit 1
  BAK_HASH="$(hash_file "$BACKUP/memory.md")" || exit 1
  [ "$SRC_HASH" = "$BAK_HASH" ] || { echo "hash mismatch; stop"; exit 1; }
fi

# 3. 校验通过后，才判断是否移动；大小写不敏感时旧/新可能是同一目录
dir_id() {
  if stat -c '%d:%i' "$1" >/dev/null 2>&1; then
    stat -c '%d:%i' "$1"
  elif stat -f '%d:%i' "$1" >/dev/null 2>&1; then
    stat -f '%d:%i' "$1"
  else
    return 1
  fi
}
same_dir() {
  [ -d "$1" ] && [ -d "$2" ] || return 1
  local a b
  a="$(dir_id "$1")" || return 1
  b="$(dir_id "$2")" || return 1
  [ "$a" = "$b" ]
}

if [ -d "$OLD" ] && [ -e "$NEW" ] && ! same_dir "$OLD" "$NEW"; then
  echo "both directories exist; stop and compare memory.md manually"; exit 1
fi
if [ -d "$OLD" ] && [ ! -e "$NEW" ]; then
  mv "$OLD" "$NEW" || { echo "rename failed; old directory preserved"; exit 1; }
fi

# 4. 移动后再次校验新目录中的 memory.md
if [ -f "$NEW/memory.md" ] && [ -f "$BACKUP/memory.md" ]; then
  NEW_HASH="$(hash_file "$NEW/memory.md")" || exit 1
  BAK_HASH="$(hash_file "$BACKUP/memory.md")" || exit 1
  [ "$NEW_HASH" = "$BAK_HASH" ] || { echo "post-move hash mismatch; recover from $BACKUP"; exit 1; }
fi
```

## Windows（PowerShell）

```powershell
$old = "$env:USERPROFILE\.claude\skills\Loji-skill"
$new = "$env:USERPROFILE\.claude\skills\loji-skill"
$backup = "$env:USERPROFILE\loji-memory-backup-$(Get-Date -Format yyyyMMdd-HHmmss)"

# 唯一备份目录；已存在则 New-Item 失败并停止
New-Item -ItemType Directory -Path $backup -ErrorAction Stop | Out-Null

if (Test-Path "$old\memory.md") {
  Copy-Item "$old\memory.md" "$backup\memory.md" -ErrorAction Stop
  $src = (Get-FileHash "$old\memory.md" -Algorithm SHA256).Hash
  $bak = (Get-FileHash "$backup\memory.md" -Algorithm SHA256).Hash
  if ($src -ne $bak) { Write-Error "hash mismatch; stop"; exit 1 }
}

# 仅当你已独立确认两个路径是同一目录后，才把它改为 $true。
# 仅大小写不同的路径字符串不能作为同一目录的证明。
$SameDirectoryConfirmed = $false

if ((Test-Path $old) -and (Test-Path $new)) {
  if (-not $SameDirectoryConfirmed) {
    Write-Error 'both paths exist. Directory identity cannot be proven from case-insensitive path strings; stop and verify manually. If confirmed, set $SameDirectoryConfirmed = $true and rerun.'
    exit 1
  }
  Write-Host "same directory confirmed manually; skipping rename"
} elseif ((Test-Path $old) -and -not (Test-Path $new)) {
  Rename-Item -LiteralPath $old -NewName (Split-Path $new -Leaf) -ErrorAction Stop
}

# 移动后再次校验
if ((Test-Path "$new\memory.md") -and (Test-Path "$backup\memory.md")) {
  $newHash = (Get-FileHash "$new\memory.md" -Algorithm SHA256).Hash
  $bakHash = (Get-FileHash "$backup\memory.md" -Algorithm SHA256).Hash
  if ($newHash -ne $bakHash) { Write-Error "post-move hash mismatch; recover from $backup"; exit 1 }
}
```

## 要点

- 同一天重复运行使用时间戳目录，不会覆盖先前备份；`mkdir` / `New-Item` 已存在即失败。
- 复制失败、哈希工具缺失或哈希不一致时立即停止。
- 打印哈希不算校验；必须像上面一样比较并检查退出状态。
- 校验成功前不移动原目录；移动后再次校验。
- POSIX 使用设备号 + inode 判断目录身份；`stat` 不可用时安全停止。
- Windows：两条路径都存在时脚本停止。仅大小写不同的字符串不被当作同一目录的证明；只有你独立确认后，才可把 `$SameDirectoryConfirmed` 改为 `$true` 并重跑。
- 不自动删除旧目录；失败时保留旧目录与外部备份，按备份路径人工恢复。
