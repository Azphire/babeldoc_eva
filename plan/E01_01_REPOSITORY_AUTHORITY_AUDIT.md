# P01 执行计划：仓库、语料、标注与历史结果审计

## 1. 执行角色与停止点

本计划仅供P01专用写入Agent `e01_p01_executor`执行。它自足，不要求读取其他计划；完成receipt后停止，不能执行P02。

本阶段只做离线、只读输入审计，并在独立评价目录写审计器和锁文件。不得调用真实翻译 API，不得创建新译文，不得开始 P02。完成后提交允许的 tracked changes，写 `READY_FOR_VALIDATION` receipt，然后停止。

主控首次message必须显式提供下列值；执行Agent不得自行补值、搜索attempt或读取其他计划：

```bash
: "${E01_REPO_ROOT:?controller must pass canonical repo root}"
: "${E01_STAGE_PLAN:?controller must pass plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md}"
: "${E01_ACCEPTED_HEAD:?controller must pass logical predecessor HEAD}"
: "${E01_BASE_SHA:?controller must pass current attempt working base}"
: "${E01_STAGE_ID:?controller must pass P01}"
: "${E01_ATTEMPT_ID:?controller must pass attempt-NNN}"
: "${E01_ATTEMPT_MODE:?NEW, RESUME_OPEN, or NEW_AFTER_DISPOSITION}"
: "${E01_DISPATCH_GENERATION:?controller must pass six-digit generation}"
: "${E01_EXECUTOR_AGENT_ID:?controller must pass actual spawned agent id}"
: "${E01_CONTROLLER_DISPOSITION:?canonical path or NONE}"
: "${E01_CONTROLLER_DISPOSITION_SHA256:?sha256 or NONE}"
test "$E01_STAGE_ID" = P01
test "$E01_STAGE_PLAN" = plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md
cd "$E01_REPO_ROOT"
if [ "$E01_ATTEMPT_MODE" = NEW_AFTER_DISPOSITION ]; then : "${E01_BATCH_ID:?controller must pass frozen batch for a later P01 attempt}"; fi
```

首次`attempt-001`必须是`E01_ATTEMPT_MODE=NEW`、`E01_DISPATCH_GENERATION=000001`、`E01_ACCEPTED_HEAD=E01_BASE_SHA=current HEAD`，且两个 disposition 值均为`NONE`。后续attempt只能按第8.7节的显式controller disposition使用`NEW_AFTER_DISPOSITION`；同一未关闭attempt恢复才可`RESUME_OPEN`。变量检查和第8.6节内嵌的 pre-identity bootstrap 之外，在 attempt identity durable 前不得打开业务输入、创建 tracked 目录或写文件。

## 2. 被测对象与 canonical 路径

```text
<repo-root>/babeldoc/**                         # 上游产品，只读
<repo-root>/examples/ci/<12 exact PDFs>          # 源语料，只读
<repo-root>/examples/ci/output_baseline/**       # 12 份历史结果，只读
<repo-root>/examples/ci/output_gpt4o_terms_once_v1/  # 本阶段必须不存在
<repo-root>/reviews/**                          # 标注与机器 review，原文件只读
<repo-root>/corpus/**                           # 语料元数据与人工标签，只读
<repo-root>/plan/**                             # 执行计划，只读
<repo-root>/evaluation/e01/**                   # 本阶段唯一 tracked 写入区
<repo-root>/.runtime/e01/bootstrap/active_batch_seed.json # canonical active identity seed
<repo-root>/.runtime/e01/<batch_id>/**          # runtime 写入区
```

不得使用 manifest 内嵌的旧 `examples/output/baseline` 路径；历史结果唯一根是 `examples/ci/output_baseline`。

## 3. 本阶段要回答什么

P01 不计算质量分数。它要证明后续测评的输入身份和能力边界：

1. 当前产品代码能否追溯到可信上游祖先，且当前相对该祖先的差异只包含数据、计划和评价目录；
2. 12 份 source 是否与 manifest 的文件名、SHA-256、页数和方向完全一致；
3. 12 份历史 PDF 是否一一存在、唯一、可打开且页数匹配；
4. 哪些标注是人工 authority，哪些只是机器草稿或 HTML 派生视图；
5. 实际 HEAD 是否支持计划使用的 CLI flags、user glossary loader 和 `translate_tracking.json`；
6. 是否存在任何可复用评价工具，以及它属于上游还是项目扩展。

这些结论决定后续是直接复用、包装、全新实现还是只做 capability probe。

## 4. 固定语料期望

| 文件 | 方向 | 页数 | SHA-256 | 人工术语行 |
| --- | --- | ---: | --- | ---: |
| `Courier-en.pdf` | en→zh | 8 | `9fcb6b5e7d5a51972d766b98518554c64ef39080371ec98b4d04570402ea275a` | 14 |
| `Vogue-en.pdf` | en→zh | 3 | `d1bfee53834180de22e3c890a08a7f7fc7cc708024189a7df265248a4f9024d9` | 0 |
| `CERNCourier-en.pdf` | en→zh | 4 | `c099e0094adf0782bd45746860c95cef6934e919f4cc7c527f48bd01a4eb0929` | 0 |
| `AramcoWorld-en-v2.pdf` | en→zh | 9 | `174cf0480ded6fb10bbbaa6368dc6b578bfd54835e2d2ff886073a23ae873663` | 0 |
| `FD-en-v2.pdf` | en→zh | 9 | `15e00ca85f0ee3ad9e3ae7a71af8808b57da6bb57f63708943b2a6b9dad4d622` | 5 |
| `Courier-zh.pdf` | zh→en | 8 | `2975c623b0bc604a4deb15f36229de512d295f69e171462f083b3c7d494bbaf1` | 0 |
| `HuaweiTech-zh.pdf` | zh→en | 6 | `2b94ce0595b233eefe12b3baa2dbcee83ae18843ace427bcd6e70cdbe6876633` | 9 |
| `ABB-zh.pdf` | zh→en | 9 | `e8249e884bea2f35239f708247367105aac029e1b758d1905eda6d5f90802f97` | 1 |
| `bull-zh.pdf` | zh→en | 9 | `c558d56210f59d35ef6ab52a7ae8e995ba7e7c82c2e400ecbf64033fe7970ce5` | 11 |
| `fd-zh.pdf` | zh→en | 6 | `d35732f1e72066e454be895feb5df1342d762a8a9ca84438914312c30dba473d` | 46 |
| `ITU-zh.pdf` | zh→en | 8 | `7439fda916c675e26b57b11fdcf66b4aa8f15324bf48f8cc980afa66a75c25f3` | 11 |
| `WIPO-zh.pdf` | zh→en | 6 | `7f3d8f31f17aab47464690c7d1c4aaaa3970525ed006ffaeec579214e3562800` | 10 |

守恒期望：12 documents、85 pages、5 en→zh、7 zh→en、8 个含术语文档、107 条人工术语。

### 4.1 历史 PDF 的固定选择表

历史 PDF 不允许靠“最像的文件名”、mtime 或目录遍历顺序择优。P01 只能从 `examples/ci/output_baseline` 根下选择下表给出的精确相对路径，并核对固定 SHA-256；表外 PDF 只登记为 `UNEXPECTED_UNSELECTED`，不能替代任一行。路径必须是普通文件，拒绝 symlink、大小写替代、重复 hardlink identity 和 realpath 越界。

| sample_id | 固定历史相对路径 | 固定 SHA-256 |
| --- | --- | --- |
| `Courier-en` | `Courier-en.b2_2.pdf` | `2b841e1abeb9bade8804f13c4044ee9663855eb9f1211772b10a9e37c50950da` |
| `Vogue-en` | `Vogue-en.b2_2.pdf` | `d9a78f2f5ad1effd288fe3aada4639b04bf691b22a98e5ed285ccd7217f2dca7` |
| `CERNCourier-en` | `CERNCourier-en.b2_2.pdf` | `33788d874c76389d05510b51e291ddd53deb6042a1bad7c1af89b8390b443971` |
| `AramcoWorld-en-v2` | `AramcoWorld-en-v2.b7_5.pdf` | `3cf5accf8fcf44b3be2747f21e859fc5bbda3a8021c2101577f1c428cbdb5b0e` |
| `FD-en-v2` | `FD-en-v2.b7_5.pdf` | `bb67a81247f4815db1ad07f82c6728a4553c335270f1f346b955aed4f08ca645` |
| `Courier-zh` | `Courier-zh.b7_5.pdf` | `c1f8863064ae5959c3a67f4d46786ade4f639c83885ecca6039d83998475dc01` |
| `HuaweiTech-zh` | `HuaweiTech-zh.b2_2.pdf` | `628f6f00ba3777c31e7428c4ab6e87ecb33b8c79825553d016c3e4adb0fa1c0f` |
| `ABB-zh` | `ABB-zh.b11_9.pdf` | `6641e584b165dd1f6dcd9ea80d4051a55e9daade0e05defc31a9c2dba63eabc3` |
| `bull-zh` | `bull-zh.b11_9.pdf` | `de0818af0a8fc0ef714f33a8c09f8191192e667976864d8c79e2a6610647267c` |
| `fd-zh` | `fd-zh.b11_9.pdf` | `68b3c435b90b6b3217d3a9879cc00100cd1637669bb0e1714fdbd2cc5c10dfc9` |
| `ITU-zh` | `ITU-zh.b11_9.pdf` | `25e134f4f66eefec3c8ba4933341311a244736a2d892473c1f91029331f61100` |
| `WIPO-zh` | `WIPO-zh.b11_9.pdf` | `28446ef8aa870eb785207b5976e43fad92bfd45e881210c84d86b20e61db2877` |

`historical_artifacts.lock.json` 必须逐行输出 `sample_id`、上述 `selected_relative_path`、经根目录 containment 检查后的 `selected_realpath`、`expected_sha256`、`actual_sha256`、`byte_size`、`page_count`、`encrypted`、`open_status` 和 `selection_status=EXACT_PLAN_PATH`。任何固定路径缺失或 hash 不符均阻塞；不得搜索别名补位。

## 5. 标注 authority 与期望计数

| 输入 | 期望 | authority |
| --- | ---: | --- |
| `corpus/manifest.json` | 12 份、85 页 | derived source inventory；必须由 PDF 重验 |
| `corpus/registry.user.json` | 12 份 | human metadata |
| `corpus/page_labels.json` | 85 页、103 个 assignment、11 类 | human source labels |
| `corpus/chain_labels.user.json` | 73 页界：9 positive、64 negative | human page-seam truth |
| `reviews/column_pairs.adjudication.json` | 24 候选：16 continue、8 no | human candidate adjudication；只覆盖候选子集 |
| `reviews/*.decisions.json` | 107 terms、53 page-kind、4 drop-cap | human decisions |
| `reviews/*.review.json` | 12 个机器 review 草稿 | machine draft；不进入 gold |
| `reviews/*.review.html` | 12 个 JSON 派生视图 | display derivative；不进入 gold |

必须保留以下区别：缺 decisions 文件、存在 decisions 但 `terms` 为空、术语在 source 零出现、嵌套术语被长项遮盖，均是不同状态。

4 条人工 drop-cap 决定当前均为 legacy `keep`；`flatten` 人工 case 为 0。53 个 page-kind 决定必须全部属于对应页 `page_labels` 的多标签集合。

## 6. 既有工具决策

本阶段只盘点并锁定，禁止 fork 或实现指标。

| 对象 | 本阶段决策 | 后续固定策略 |
| --- | --- | --- |
| `babeldoc.main.cli()` / `create_parser()` | 只读探测 | `REUSE_UNCHANGED`；P08 调用原入口，不 fork、不 monkeypatch |
| `babeldoc.glossary.Glossary.from_csv()` | 只读探测签名与行为 fixture | `REUSE_UNCHANGED`；P07/P08 直接调用验证，不复制 |
| 上游 `translate_tracking.json` producer/schema | 用已有历史或最小离线 fixture确认 schema；不得生成付费结果 | `READ_ONLY_REFERENCE`；不修改 producer |
| E01 tracking consumer | 本阶段只登记 owner，不实现 | `NEW_IMPLEMENTATION`；P04 在 `evaluation/e01` 新写 consumer |
| 当前 checkout 中的 `tools/eval_report.py` | 记录存在性、blob 和 import；不得运行 | `DO_NOT_FORK`；它不是纯上游正式接口 |
| 其他项目中的 magazine/ArticleIR/Repair/HITL 工具 | 不查找、不复制 | `DO_NOT_FORK`；纯上游机制仅 `PROBE_ONLY` |
| PDF geometry evaluator | 本阶段不实现 | `NEW_IMPLEMENTATION`；P03 在 `evaluation/e01` 实现 |
| seam/LTCR/glossary evaluator | 本阶段不实现 | `NEW_IMPLEMENTATION`；P04 在 `evaluation/e01` 实现 |
| 自定义 GPT-4o 自动 MQM evaluator | 本阶段不实现 | `NEW_IMPLEMENTATION`；P05 在 `evaluation/e01` 实现 |
| Agent proxy/capability/report harness | 本阶段不实现 | `NEW_IMPLEMENTATION`；P06 在 `evaluation/e01` 实现 |

`tool_reuse.lock.json` 的每一行只允许一个原子 `object_id` 和一个 `strategy`。`strategy` 只能取 `REUSE_UNCHANGED`、`NEW_IMPLEMENTATION`、`PINNED_DEPENDENCY`、`PROBE_ONLY`、`READ_ONLY_REFERENCE`、`DO_NOT_FORK`；同一行不得并列多个对象，也不得出现 `DO_NOT_FORK/READ_ONLY_REFERENCE` 这类组合值。固定第三方 PDF/JSON 库逐包登记为 `PINNED_DEPENDENCY`；上述四类 evaluator 分四行登记为 `NEW_IMPLEMENTATION`。不得留下“可任选”。

## 7. 允许写入与禁止动作

允许新增：

```text
evaluation/e01/bootstrap/**
evaluation/e01/frozen/audit/**
.runtime/e01/bootstrap/active_batch_seed.json
.runtime/e01/<batch_id>/control/**
.runtime/e01/<batch_id>/audit/**
```

禁止：

- 修改 P01 逻辑 `accepted_head_sha` 中已经存在且不属于上述 P01 allowlist 的 tracked file，包括根 `.gitignore`；后续 `NEW_AFTER_DISPOSITION` attempt 可以修复 P01 在先前 attempt 中新增的 `evaluation/e01/bootstrap/**` 与 `evaluation/e01/frozen/audit/**`，但全 stage diff 仍从同一 accepted head 计算，不能越出 P01 allowlist；
- 修改或规范化原始 annotation；迁移只能在 derived lock 中表示；
- 修改 Git remote、push、fetch 后自动切换引用；
- 访问真实 API、读取或打印 `OPENAI_API_KEY`；
- 创建新 output root；
- 从 `examples/ci` 递归发现 source；只能使用 manifest 的 12 个精确文件；
- 以当前树自己的 hash 证明产品纯净。

## 8. 原子执行步骤

### 8.1 固定 repo 与 Git identity

先按 8.6 原子建立或恢复 active batch seed；`E01_STAGE_ID=P01`、`E01_ATTEMPT_ID` 和 `E01_ATTEMPT_MODE` 必须由主控显式派发。只有 seed 验证通过后才能创建派发指定的 P01 attempt 目录；这样即使后续 authority 阻塞，也能在固定路径写合法 receipt。随后记录 repo realpath、当前 branch、HEAD、全部 worktree。启动时如已有多个 task worktree、detached HEAD 或 staged/tracked 脏改动，返回 `BLOCKED_AUTHORITY`；不自行清理。

寻找可信 `upstream_reference_commit`：优先使用已有 remote-tracking upstream commit；没有可用 remote 时，沿当前 ancestry 找到数据/计划/评价提交之前的最近祖先。必须证明该 reference 的产品 blobs 与当前产品 blobs相同；无法唯一证明时停止，不能联网换一个相似版本顶替。

### 8.2 冻结产品树

`product_tree.lock.json` 至少包括：

```text
babeldoc/**
root pyproject and dependency lock files
CLI entry-point declarations
bundled prompt/template files
```

逐文件保存 path、mode、blob SHA、content SHA、reference commit。检查产品代码不 import `evaluation.e01`、`reviews`、`corpus` 或 magazine extension。

### 8.3 审计 source 与历史结果

- 读取 `corpus/manifest.json`，删除其中 `baseline` 子对象后生成净化 view；
- 对 12 个精确 source 重算 SHA、页数、MediaBox/CropBox、rotation；
- 历史根只按 4.1 的 12 条精确相对路径取件，不进行 glob 排名或候选解析；每个固定文件的 path、SHA-256、可打开性和页数都必须匹配。缺 PDF、hash 漂移、损坏、加密或页数不符均在付费前阻塞；
- 对历史根另做完整递归 inventory；额外 PDF、sidecar 和 working 文件只登记，绝不能替换固定表中的 PDF；
- 历史 sidecar、working、tracking、log 可以缺失，但必须逐项记录 `PRESENT/ABSENT/AMBIGUOUS`。

### 8.4 审计 annotation

原始文件不改。derived inventory 每行保存 raw blob SHA、JSON pointer、detected schema、authority class 和 migration code。

- 两个 legacy decisions 缺 version/sample 要显式迁移；
- `Courier-zh` 的 `terms: []` 与没有 decisions 文件分开；
- 11 个定向嵌套术语只登记，不去重；
- Huawei notes 中的自然语言页数不能覆盖结构化页数 6；
- review JSON/HTML 只保存文件级计数/hash，不把其中 960 个机器候选加入分母。
- 冻结决定分支 authority：107 条术语决定属于 term authority、53 条 page-kind 决定属于 page-policy authority；4 条 drop-cap 决定全部是 en→zh 的 legacy `keep`，故本批映射为 `drop_cap_keep_zh=4`、`drop_cap_keep_en=0`、`drop_cap_flatten=0`。机器 review 不得增加 branch case。P02 的每个 metric 只能使用自己的精确 decision-branch 子集，不能从五个全局值任取。

### 8.5 探测上游能力

使用本地 parser 和代码/fixture，生成 `upstream_capabilities.lock.json`：

- 实际 version、HEAD、CLI flag 集；
- OpenAI model/key、glossary、ignore-cache、no-auto-glossary、no-dual、watermark、working-dir flags；
- `Glossary.from_csv()` 的位置、签名、语言过滤语义；
- tracking producer、默认触发条件、相对 working-dir 路径；
- tracking 是否包含 page/cross_page/cross_column、source、final paragraph、LLM input/output；
- ArticleIR、article reflow、Repair loop、two-stage HITL consumer 的能力缺失证据；
- 顶层 `tools/eval_report.py` 是否属于可信上游 reference。

能力缺失必须有至少两类证据：入口/配置 probe 加代码或产物 schema probe；单独 `rg` 未命中不足以证明。

### 8.6 无仓库代码依赖的 pre-identity bootstrap

P01 不能先调用一个尚不存在的 `evaluation/e01/bootstrap/write_p01_control.py`。因此第一次写任何 tracked 文件前，执行者必须原样运行下面这一段仅依赖 Python 标准库与 `git` 的内嵌 bootstrap。它不 import 仓库模块、不安装依赖、不读取业务输入；唯一写入是 canonical `.runtime/e01/**` identity/control 文件。禁止把代码抄成临时仓库脚本或自行简化。

```bash
if [ "$E01_ATTEMPT_MODE" = NEW_AFTER_DISPOSITION ]; then
  : "${E01_BATCH_ID:?controller must pass frozen batch ID}"
else
  E01_DISPATCHED_BATCH_ID="${E01_BATCH_ID-}"
  E01_BATCH_ID="$(PYTHONDONTWRITEBYTECODE=1 python -B - \
  "$E01_REPO_ROOT" "$E01_STAGE_PLAN" "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA" \
  "$E01_ATTEMPT_ID" "$E01_ATTEMPT_MODE" "$E01_DISPATCH_GENERATION" \
  "$E01_CONTROLLER_DISPOSITION" "$E01_CONTROLLER_DISPOSITION_SHA256" <<'PY'
import datetime
import errno
import hashlib
import json
import os
import pathlib
import subprocess
import sys

repo_arg, plan_path, accepted, working_base, attempt_id, mode, generation, disposition, disposition_hash = sys.argv[1:]
repo = pathlib.Path(repo_arg).resolve(strict=True)
os.chdir(repo)

def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

def canonical_bytes(obj):
    payload = (
        json.dumps(
            obj,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    ).encode("utf-8")

    if not payload.endswith(b"\n") or b"\r" in payload:
        raise SystemExit("canonical JSON must use exactly one LF terminator")
    return payload

def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def read_json(path):
    raw = pathlib.Path(path).read_bytes()
    obj = json.loads(raw.decode("utf-8"))
    if raw != canonical_bytes(obj):
        raise SystemExit(f"non-canonical control JSON: {path}")
    return obj, raw

def sync_parent_best_effort(parent):
    # Windows 不支持通过普通目录 fd 执行 fsync。
    if os.name == "nt":
        return "SKIPPED_UNSUPPORTED_WINDOWS"

    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    try:
        directory_fd = os.open(os.fspath(parent), flags)
    except OSError as exc:
        unsupported = {
            getattr(errno, "EACCES", -1),
            getattr(errno, "EBADF", -1),
            getattr(errno, "EINVAL", -1),
            getattr(errno, "ENOTSUP", -1),
            getattr(errno, "EOPNOTSUPP", -1),
            getattr(errno, "EPERM", -1),
        }
        if exc.errno in unsupported:
            return f"SKIPPED_UNSUPPORTED_ERRNO_{exc.errno}"
        raise

    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)

    return "FSYNCED"


def publish_exclusive(path, payload):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_EXCL
        | getattr(os, "O_BINARY", 0)
    )

    try:
        fd = os.open(os.fspath(path), flags, 0o600)
    except FileExistsError:
        if path.read_bytes() != payload:
            raise SystemExit(f"immutable collision: {path}")
        return "ALREADY_IDENTICAL"

    try:
        remaining = memoryview(payload)
        while remaining:
            written = os.write(fd, remaining)
            if written <= 0:
                raise OSError("zero-byte write while publishing immutable file")
            remaining = remaining[written:]
        os.fsync(fd)
    finally:
        os.close(fd)

    if path.read_bytes() != payload:
        raise SystemExit(f"post-write byte verification failed: {path}")

    sync_parent_best_effort(path.parent)
    return "CREATED"

plan_names = [f"E01_{i:02d}_" for i in range(17)]
plan_files = []
for prefix in plan_names:
    matches = sorted(pathlib.Path("plan").glob(prefix + "*.md"))
    if len(matches) != 1:
        raise SystemExit(f"expected exactly one plan for {prefix}")
    plan_files.append(matches[0])
plan_hashes = {p.as_posix(): sha_file(p) for p in plan_files}
if plan_path != "plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md" or plan_path not in plan_hashes:
    raise SystemExit("wrong P01 stage plan")
if not (attempt_id.startswith("attempt-") and len(attempt_id) == 11 and attempt_id[-3:].isdigit()):
    raise SystemExit("invalid attempt id")
if len(generation) != 6 or not generation.isdigit() or generation == "000000":
    raise SystemExit("invalid dispatch generation")
repo_real = pathlib.Path(git("rev-parse", "--show-toplevel")).resolve(strict=True)
branch = git("symbolic-ref", "--quiet", "--short", "HEAD")
head = git("rev-parse", "HEAD")
if repo_real != repo or head != working_base:
    raise SystemExit("repo or dispatched working base mismatch")
if git("rev-parse", "--is-inside-work-tree") != "true":
    raise SystemExit("not inside worktree")
active = pathlib.Path(".runtime/e01/bootstrap/active_batch_seed.json")

if active.exists():
    seed, seed_raw = read_json(active)
    required = {"schema_version", "batch_id", "created_at_utc", "repo_realpath", "branch", "worktree_realpath", "initial_head_sha", "plan_set_sha256s", "immutable_seed_path", "first_attempt_id"}
    if set(seed) != required or seed["schema_version"] != "e01.active_batch_seed.v1":
        raise SystemExit("invalid active seed schema")
    if seed["repo_realpath"] != str(repo) or seed["worktree_realpath"] != str(repo) or seed["branch"] != branch or seed["plan_set_sha256s"] != plan_hashes:
        raise SystemExit("active seed identity drift")
    immutable = pathlib.Path(seed["immutable_seed_path"])
    if immutable.as_posix() != f".runtime/e01/{seed['batch_id']}/control/batch_seed.json":
        raise SystemExit("invalid immutable seed path")
    publish_exclusive(immutable, seed_raw)
else:
    if mode != "NEW" or attempt_id != "attempt-001" or generation != "000001" or accepted != working_base or disposition != "NONE" or disposition_hash != "NONE":
        raise SystemExit("first bootstrap must be NEW attempt-001 generation 000001")
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    basic = now.strftime("%Y%m%dT%H%M%SZ")
    batch_id = f"e01-{basic}-{head[:12]}"
    immutable_path = f".runtime/e01/{batch_id}/control/batch_seed.json"
    seed = {
        "batch_id": batch_id,
        "branch": branch,
        "created_at_utc": now.isoformat().replace("+00:00", "Z"),
        "first_attempt_id": "attempt-001",
        "immutable_seed_path": immutable_path,
        "initial_head_sha": head,
        "plan_set_sha256s": plan_hashes,
        "repo_realpath": str(repo),
        "schema_version": "e01.active_batch_seed.v1",
        "worktree_realpath": str(repo),
    }
    seed_raw = canonical_bytes(seed)
    publish_exclusive(active, seed_raw)
    publish_exclusive(pathlib.Path(immutable_path), seed_raw)

batch_id = seed["batch_id"]
stage_dir = pathlib.Path(f".runtime/e01/{batch_id}/control/stages/P01/{attempt_id}")
identity_path = stage_dir / "attempt_identity.json"
dispatch_path = stage_dir / "dispatches" / f"{generation}.json"
receipt_path = stage_dir / "receipt.json"
if receipt_path.exists():
    raise SystemExit("attempt already closed")

if mode == "NEW":
    if attempt_id != "attempt-001" or generation != "000001" or accepted != seed["initial_head_sha"] or working_base != accepted or disposition != "NONE" or disposition_hash != "NONE":
        raise SystemExit("invalid NEW identity")
    identity = {
        "accepted_head_sha": accepted,
        "attempt_id": attempt_id,
        "attempt_origin_sha": working_base,
        "batch_id": batch_id,
        "branch": branch,
        "creator_generation": generation,
        "creator_mode": mode,
        "repo_realpath": str(repo),
        "schema_version": "e01.stage_attempt_identity.v1",
        "stage_id": "P01",
        "stage_plan_path": plan_path,
        "stage_plan_sha256": plan_hashes[plan_path],
        "worktree_realpath": str(repo),
    }
    previous_dispatch_hash = None
elif mode == "RESUME_OPEN":
    identity, _ = read_json(identity_path)
    if identity["accepted_head_sha"] != accepted or identity["stage_plan_sha256"] != plan_hashes[plan_path]:
        raise SystemExit("resume identity drift")
    prior_number = int(generation) - 1
    if prior_number < 1:
        raise SystemExit("resume generation must follow a prior dispatch")
    prior_path = stage_dir / "dispatches" / f"{prior_number:06d}.json"
    prior, prior_raw = read_json(prior_path)
    if prior["generation"] != f"{prior_number:06d}" or disposition != "NONE" or disposition_hash != "NONE":
        raise SystemExit("invalid resume predecessor")
    if subprocess.call(["git", "merge-base", "--is-ancestor", prior["observed_head_sha"], working_base]) != 0:
        raise SystemExit("resume base is not a descendant of the prior dispatched head")
    previous_dispatch_hash = hashlib.sha256(prior_raw).hexdigest()
else:
    raise SystemExit("pre-identity bootstrap only handles NEW or RESUME_OPEN; NEW_AFTER_DISPOSITION uses the committed bootstrap writer")

publish_exclusive(identity_path, canonical_bytes(identity))
recovery_base = identity["attempt_origin_sha"] if mode == "NEW" else prior["observed_head_sha"]
recovered = git("rev-list", "--reverse", f"{recovery_base}..{working_base}").splitlines() if working_base != recovery_base else []
dispatch_obj = {
    "accepted_head_sha": accepted,
    "attempt_id": attempt_id,
    "batch_id": batch_id,
    "controller_disposition_path": None,
    "controller_disposition_sha256": None,
    "dispatched_working_base_sha": working_base,
    "generation": generation,
    "mode": mode,
    "observed_head_sha": head,
    "previous_dispatch_sha256": previous_dispatch_hash,
    "recovered_head_advance_commits": recovered,
    "schema_version": "e01.stage_dispatch.v1",
    "stage_id": "P01",
}
publish_exclusive(dispatch_path, canonical_bytes(dispatch_obj))
print(batch_id)
PY
)"
  if [ -n "$E01_DISPATCHED_BATCH_ID" ]; then test "$E01_BATCH_ID" = "$E01_DISPATCHED_BATCH_ID"; fi
fi
case "$E01_BATCH_ID" in e01-[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]T[0-9][0-9][0-9][0-9][0-9][0-9]Z-[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]) ;; *) exit 64 ;; esac
E01_STAGE_DIR=".runtime/e01/${E01_BATCH_ID}/control/stages/P01/${E01_ATTEMPT_ID}"
test "$(git rev-parse HEAD)" = "$E01_BASE_SHA"
```

内嵌 bootstrap 用 binary exclusive-create、强制 file `fsync`、写后逐字节回验、best-effort parent directory sync 和 canonical JSON 解决“脚本尚不存在”的自举死锁。active seed 是唯一 batch discovery 入口；immutable seed 若在两次 create 间崩溃，只能按 active seed 明示路径补建同字节副本。它也写 attempt identity 与当前 dispatch generation；`RESUME_OPEN` 可以锁定一次“已 commit、无 receipt”的 descendant HEAD，不会把提交遗失。它不支持 `NEW_AFTER_DISPOSITION`：能产生 closed receipt 的 attempt 已经完成正式 bootstrap 实现，后续必须使用正式 writer 并验证 disposition。

本批新 seed 只能由上述 binary publisher 产生；active seed 与 immutable seed 必须逐字节相同，各恰为 2279 bytes，且不得包含 `0x0D`。文件自身 `fsync` 是强制步骤；Windows 不支持普通目录 fd 的 `fsync` 时，`sync_parent_best_effort()` 固定返回 `SKIPPED_UNSUPPORTED_WINDOWS`，不得把该值加入或改变 2279-byte seed schema/bytes，而必须把 `directory_sync_mode=SKIPPED_UNSUPPORTED_WINDOWS` 写入 P01 的非 seed control/audit evidence。正式 `write_p01_control.py` 的所有 canonical JSON writer 必须复用同一 `canonical_bytes()`、`O_BINARY`、file `fsync`、post-write byte verification、exclusive-create/immutable-collision 与 directory-sync 规则，不得退化为文本模式写入。

attempt identity durable 后，P01 的第一项 tracked 开发工作就是实现 `write_p01_control.py` 与 schema，然后立即运行 `import-preidentity --active-seed ... --attempt-identity ... --dispatch ... --strict --rehash-all`。该命令必须逐字段、逐 hash、逐 canonical bytes 回验内嵌 bootstrap 的 seed、identity、所有连续 dispatch records、repo/branch/worktree、17 个 plan hash 和 ancestry；绝不能重写这些文件。对于尚未进入 journal 的已验证 pre-identity dispatch，正式 `init-stage-attempt/import-preidentity` 只可用 canonical payload/event producer exclusive-create对应 `DISPATCH_BOUND`，若该事件已存在则只允许同字节；其余内容只读。正式实现与内嵌语义不一致时立即 `ABORTED_PROTOCOL`，不得继续业务审计。

审计通过后写 `batch_identity.lock.json`，包含 active/immutable seed path/hash、repo、branch、worktree、initial HEAD、reference commit、17 个 plan-set hashes 和四个 canonical root。若审计阻塞，receipt 仍使用 seed 已保存的 batch ID，并把未能完成的 lock 作为 block evidence，而不是另建 batch。后续不得换 batch ID。时间戳只允许在 seed、batch identity 与 controller validation/acceptance 中出现。

### 8.7 P01 自足的 receipt 与 handoff 合同

P01 不得等待 P02 才知道如何交接。P01 必须新增并由 `verify_p01.py` 直接加载以下 bootstrap schema：

```text
evaluation/e01/bootstrap/schemas/stage_receipt.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/handoff_manifest.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/stage_attempt_identity.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/stage_dispatch.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/stage_journal_event.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_validation_intent.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_verifier_result.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_verifier_index.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_disposition.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/artifact_index.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/receipt_write_input.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/executor_test_result.bootstrap.v1.schema.json
```

attempt 首次必须由主控派发为 `attempt-001`；后续值只能来自主控 disposition 明示的连续后继，executor 不能递增或发现。若 mode=`RESUME_OPEN`，只有该 attempt 尚无 receipt 才能从 journal 恢复；任意 receipt 一旦存在，该 attempt 永久关闭。当前 attempt 的精确输出路径为：

```text
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/receipt.json
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/handoff_manifest.json
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/dispatches/<generation>.json
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/journal/events/<sequence>.json
```

P01 bootstrap journal 使用逐事件 immutable 文件，不使用可能 torn-write 的 JSONL。`write_p01_control.py` 必须实现 `init-stage-attempt`、`build-journal-payload`、`append-stage-journal`、`verify-stage-journal`：init 验证主控派发的 stage/attempt/mode/generation/双 HEAD/disposition 后，NEW/NEW_AFTER_DISPOSITION exclusive-create identity 与 generation-000001 dispatch；RESUME_OPEN 保持 identity 原 bytes，只追加连续 dispatch。payload producer 按 event type 接受封闭字段并生成严格 JSON；append 以六位连续序号、前一事件 hash 和 payload 形成 hash chain，file+parent `fsync` 后 exclusive-create；verify 要求从 `000001.json` 连续无缺口、无 extra、hash chain 完整且 receipt 状态一致。

journal `event_type` 是封闭枚举：`DISPATCH_BOUND`、`PREDECESSOR_VERIFIED`、`MILESTONE_STARTED`、`MILESTONE_COMPLETED`、`HEAD_ADVANCED`、`RECOVERED_HEAD_ADVANCE`、`REVIEW_SPAWN_INTENT`、`REVIEW_SPAWN_RESULT`、`PAID_REQUEST_INTENT`、`PAID_REQUEST_RESULT`、`TERMINAL_PREPARED`。事件固定字段为 schema version、batch/stage/attempt、sequence、event type、previous event hash、payload ref/hash；payload 必须匹配 event-type 专用 schema，并位于同 attempt 的 `journal/payloads/`。`HEAD_ADVANCED`/`RECOVERED_HEAD_ADVANCE` payload 固定含 old/new HEAD、按顺序 commit SHA 和 changed-path digest；`DISPATCH_BOUND` 固定引用同 generation dispatch hash；intent/result 必须以 request/task key 与 generation 配对。不得含自由文本密钥。receipt 只能在最后一个 `TERMINAL_PREPARED` 事件已绑定全部 producer inputs 后发布；receipt 发布后 init/append/业务 writer 必须拒绝。`RESUME_OPEN` 只能验证并续写同一 open attempt；`NEW_AFTER_DISPOSITION` 必须验证 canonical disposition path/hash 和 authorized next attempt。禁止扫描 attempt 目录、按最大 attempt 编号或 mtime推断值；在已知 attempt 内验证连续 dispatch/event 编号不属于 discovery。

`receipt.json` 必须拒绝未知字段，并完整包含：

```text
schema_version = e01.stage_receipt.v1
batch_id
stage_id = P01
attempt_id = attempt-NNN
attempt = positive integer NNN
stage_plan_path = plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md
stage_plan_sha256
plan_set_sha256s                     # 17 个 path -> sha256，按 path 排序
executor_name = e01_p01_executor
executor_agent_id
repo_realpath
branch
worktree_realpath
upstream_reference_commit
accepted_head_sha                    # P01 固定为 batch initial HEAD
attempt_origin_sha                   # NEW 为 accepted HEAD；修复 attempt 为 closed receipt HEAD
last_dispatch_base_sha               # 最后一个 dispatch 的 working base
head_sha
commits[]                            # 有序 commit SHA；可为空
prior_accepted_receipts = []         # P01 必须为空
executor_outcome
input_artifacts[]
output_artifacts[]
tests[]
invariants{}
data_failures[]
handoff_manifest_path
handoff_manifest_sha256
block
next_stage_suggested                 # READY 时 P02；其余状态 JSON null
```

`executor_outcome` 只能取 `READY_FOR_VALIDATION`、`BLOCKED_EXTERNAL`、`BLOCKED_AUTHORITY`、`BLOCKED_PERMISSION`、`BLOCKED_PLAN_AMBIGUITY`、`ABORTED_PROTOCOL`。`block` 在 READY 时必须为 null；其余状态必须含 `code`、`message`、`evidence_refs[]`，且 `next_stage_suggested=null`。`tests[]` 每项固定含 `command_id`、`argv_redacted[]`、`exit_code`、`stdout_sha256`、`stderr_sha256`；不得存密钥或未脱敏命令。

嵌套字段也不得自由发挥：`plan_set_sha256s` 是 17 键对象，键为 repo-relative plan path、值为 64 位小写 hex；`commits[]` 是从 `accepted_head_sha..head_sha` 按 ancestry 顺序得到的全部 40 位 commit SHA，包含先前 closed repair attempt 已保留的 stage commits，不能只列最后一次 resume。`input_artifacts[]` 与 `output_artifacts[]` 每项只有 `artifact_id`、`path`、`sha256`。`data_failures[]` 每项只有 `failure_id`、`scope`、`reason_code`、`evidence_refs[]`。`invariants` 必须且只能含六个布尔键：`plan_hashes_unchanged`、`branch_unchanged`、`worktree_unchanged`、`protected_hashes_unchanged`、`stage_scope_respected`、`next_stage_started`；READY 时前五项为 true、最后一项为 false。API/process/request 计数不是 receipt invariant，只能进入 handoff 中的独立事实 artifact；P09 也不得为 receipt 增加 launch 专用键。receipt 不得包含任何时间戳；时间只允许存在于 batch seed、batch identity 和主控 validation/acceptance。若在 reference 审计前阻塞，`upstream_reference_commit` 可为 null；READY 时必须为 40 位 SHA。

`handoff_manifest.json` 也必须拒绝未知字段，并完整包含 `schema_version=e01.handoff_manifest.v1`、`batch_id`、`stage_id=P01`、`attempt_id`、`producer_head_sha`、`artifacts[]`。每个 artifact 行固定包含：

```text
artifact_id
path                    # repo-relative 或 .runtime-relative；禁止绝对路径和 ..
sha256
byte_size
producer_stage = P01
schema_version          # 非 schema 产物用 null
sensitivity             # PUBLIC | INTERNAL | SOURCE_ONLY | TARGET_SENSITIVE | SECRET
content_type
```

artifact 按 `artifact_id` 排序、ID/path 唯一。handoff 不包含 receipt 自身，避免循环 hash；receipt 保存 handoff hash，receipt hash 由主控在 P01 验收时外部计算。P01 bootstrap verifier 必须同时校验 JSON Schema、路径 containment、artifact 重哈希、plan-set 17 个 hash、`prior_accepted_receipts=[]` 和 receipt/handoff 互引。

### 8.8 P01 bootstrap 原子 writer 与主控 acceptance

P01 不得手工拼接 receipt/handoff。必须实现 `evaluation/e01/bootstrap/write_p01_control.py`，其 CLI 和顺序固定为：

```bash
export PYTHONDONTWRITEBYTECODE=1
: "${E01_EXECUTOR_OUTCOME:?READY_FOR_VALIDATION or a legal blocked/aborted outcome}"
: "${E01_TERMINAL_SEQUENCE:?next six-digit journal sequence}"
case "$E01_EXECUTOR_OUTCOME" in
  READY_FOR_VALIDATION) E01_RECEIPT_TERMINAL_ARGS=(--next-stage P02) ;;
  BLOCKED_EXTERNAL|BLOCKED_AUTHORITY|BLOCKED_PERMISSION|BLOCKED_PLAN_AMBIGUITY|ABORTED_PROTOCOL)
    : "${E01_BLOCK_CODE:?required for non-ready receipt}"
    : "${E01_BLOCK_EVIDENCE_REF:?canonical repo-relative evidence for non-ready receipt}"
    E01_RECEIPT_TERMINAL_ARGS=(--next-stage NONE --block-code "$E01_BLOCK_CODE" --block-evidence-ref "$E01_BLOCK_EVIDENCE_REF")
    ;;
  *) exit 64 ;;
esac
if [ "$E01_ATTEMPT_MODE" = NEW_AFTER_DISPOSITION ]; then
  python -B evaluation/e01/bootstrap/write_p01_control.py init-stage-attempt \
    --active-seed .runtime/e01/bootstrap/active_batch_seed.json \
    --batch-id "$E01_BATCH_ID" --stage P01 --attempt-id "$E01_ATTEMPT_ID" \
    --mode "$E01_ATTEMPT_MODE" \
    --dispatch-generation "$E01_DISPATCH_GENERATION" \
    --accepted-head "$E01_ACCEPTED_HEAD" --working-base "$E01_BASE_SHA" \
    --controller-disposition "$E01_CONTROLLER_DISPOSITION" \
    --controller-disposition-sha256 "$E01_CONTROLLER_DISPOSITION_SHA256" \
    --plan "$E01_STAGE_PLAN" \
    --out "$E01_STAGE_DIR/attempt_identity.json"
else
  python -B evaluation/e01/bootstrap/write_p01_control.py import-preidentity \
    --active-seed .runtime/e01/bootstrap/active_batch_seed.json \
    --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
    --dispatch "$E01_STAGE_DIR/dispatches/$E01_DISPATCH_GENERATION.json" \
    --strict --rehash-all
fi
python -B evaluation/e01/bootstrap/write_p01_control.py verify-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" --strict --rehash-all
python -B evaluation/e01/bootstrap/write_p01_control.py build-artifact-index \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --artifact-spec 'artifact_id|repo-relative-path|schema-version-or-null|sensitivity|content-type' \
  --out "$E01_STAGE_DIR/artifact_index.json"
python -B evaluation/e01/bootstrap/write_p01_control.py build-receipt-input \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --executor-agent-id "$E01_EXECUTOR_AGENT_ID" \
  --executor-outcome "$E01_EXECUTOR_OUTCOME" \
  --test-result "$E01_STAGE_DIR/tests/<command-id>.json" \
  --invariant plan_hashes_unchanged=true --invariant branch_unchanged=true \
  --invariant worktree_unchanged=true --invariant protected_hashes_unchanged=true \
  --invariant stage_scope_respected=true --invariant next_stage_started=false \
  --input-artifact-id '<repeat for every input ID>' \
  --output-artifact-id '<repeat for every output ID>' \
  "${E01_RECEIPT_TERMINAL_ARGS[@]}" \
  --out "$E01_STAGE_DIR/receipt_write_input.json"
python -B evaluation/e01/bootstrap/write_p01_control.py build-journal-payload \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --event-type TERMINAL_PREPARED \
  --evidence-ref "artifact_index=$E01_STAGE_DIR/artifact_index.json" \
  --evidence-ref "receipt_input=$E01_STAGE_DIR/receipt_write_input.json" \
  --out "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json"
python -B evaluation/e01/bootstrap/write_p01_control.py append-stage-journal \
  --attempt-identity "$E01_STAGE_DIR/attempt_identity.json" \
  --sequence "$E01_TERMINAL_SEQUENCE" --event-type TERMINAL_PREPARED \
  --payload "$E01_STAGE_DIR/journal/payloads/terminal_prepared.json" \
  --out "$E01_STAGE_DIR/journal/events/$E01_TERMINAL_SEQUENCE.json"
python -B evaluation/e01/bootstrap/write_p01_control.py write-handoff \
  --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" \
  --artifact-index "$E01_STAGE_DIR/artifact_index.json" \
  --out "$E01_STAGE_DIR/handoff_manifest.json"
python -B evaluation/e01/bootstrap/write_p01_control.py write-receipt \
  --batch-id "$E01_BATCH_ID" --attempt-id "$E01_ATTEMPT_ID" \
  --plan plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md \
  --accepted-head "$E01_ACCEPTED_HEAD" \
  --receipt-input "$E01_STAGE_DIR/receipt_write_input.json" \
  --handoff "$E01_STAGE_DIR/handoff_manifest.json" \
  --out "$E01_STAGE_DIR/receipt.json"
```

`artifact-spec` 是 repeatable 参数，五段分别为 ID、canonical repo-relative path、schema version（无则字面量 `null`）、sensitivity、content type；字段内禁止 `|`。producer 自行做 containment、hash、size、排序、去重，调用方不得提供 hash/size。非READY时 artifact specs 必须包含 `E01_BLOCK_EVIDENCE_REF`，且 receipt output artifact ID与之对应。每条 executor test 必须先由 `record-executor-test --attempt-identity ... --command-id ... --argv-redacted-json ... --out ... -- <actual argv>` 生成；`build-receipt-input` 只接受这些 canonical test result path，重哈希后投影允许字段。READY 必须 `--next-stage P02` 且不能给 block；blocked/aborted使用数组派生的 `--next-stage NONE --block-*`，writer 生成 JSON null，不能把 `NONE` 写进 JSON。

所有 producer/writer subcommand 都须自行读取 current HEAD/repo/branch/worktree、重哈希输入、排序 JSON、`fsync` 临时文件及父目录，再以同目录原子 exclusive-create 发布。`init-stage-attempt`自身负责以containment-safe方式创建canonical parent目录；调用方不得预先`mkdir`。若 canonical 目标已存在，只允许新计算 bytes 与现有 bytes 完全相同后返回 idempotent success；不同字节必须非零退出，禁止覆盖、rename-overwrite 或删除旧 attempt。`write-receipt` 从 identity/dispatch chain 派生 `attempt_origin_sha` 与 `last_dispatch_base_sha`，固定写 `accepted_head_sha` 和 `prior_accepted_receipts=[]`，拒绝调用方注入 derived 字段或时间戳，并在发布前验证 journal；receipt 发布后该 attempt 的 journal/writer 永久关闭。`artifact_index.json` 与 `receipt_write_input.json` 是可复算的 schema-validated inputs；它们不属于权威交接证据，但有明确 producer，不允许执行者手写所谓 canonical draft。

P01 bootstrap 还必须实现与后续共同 harness 相同的 controller validation 协议。canonical 目录和命令固定为：

```bash
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P01/$E01_ATTEMPT_ID"
python -B evaluation/e01/bootstrap/write_p01_control.py begin-controller-validation \
  --batch-id "$E01_BATCH_ID" --stage P01 --attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_P01_RECEIPT" --handoff "$E01_P01_HANDOFF" \
  --expected-head "$E01_HEAD_SHA" --plan plan/E01_01_REPOSITORY_AUTHORITY_AUDIT.md \
  --expect-command p01_bootstrap_strict \
  --expect-command p01_receipt_handoff_rehash \
  --expect-command p01_git_diff_check \
  --expect-command p01_git_scope \
  --expect-command p01_protected_rehash \
  --out "$E01_VALIDATION_DIR/validation_intent.json"

python -B evaluation/e01/bootstrap/write_p01_control.py record-controller-verifier \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --command-id '<one expected literal>' \
  --argv-redacted-json '<JSON array with secrets replaced by REDACTED>' \
  --out "$E01_VALIDATION_DIR/verifier_results/<same-command-id>.json" \
  -- '<the exact frozen read-only command and argv>'

python -B evaluation/e01/bootstrap/write_p01_control.py seal-controller-verifier-index \
  --intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --results-dir "$E01_VALIDATION_DIR/verifier_results" \
  --out "$E01_VALIDATION_DIR/verifier_index.lock.json"

python -B evaluation/e01/bootstrap/write_p01_control.py write-controller-acceptance \
  --validation-intent "$E01_VALIDATION_DIR/validation_intent.json" \
  --verifier-index "$E01_VALIDATION_DIR/verifier_index.lock.json" \
  --acceptance-outcome "$E01_ACCEPTANCE_OUTCOME" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/accepted/P01.json"
```

`begin-controller-validation` exclusive-create intent，并在首次调用时固定一次 `created_at_utc`；恢复只允许 byte-identical input 读取同一 intent。`record-controller-verifier` 实际执行 `--` 后命令，只在结果 JSON 保存脱敏 argv、exit code、stdout/stderr SHA-256 与 byte counts，不保存原始流；每个 command ID 一文件且 exclusive-create。`seal-controller-verifier-index` 要求 intent 中五个 ID 恰好各有一份 exit 0 结果，无 extra/重复，并重哈希 intent、receipt、handoff。任何 verifier 非零时不得 seal；修复需要新 attempt。

`write-controller-acceptance` 只消费 canonical intent 与 sealed index，不再接受调用方传入 timestamp、receipt/hash、HEAD 或 verifier ID。它从已验证 intent/index 派生 `e01.controller_acceptance.v1`，字段只能为 `schema_version`、`batch_id`、`stage_id`、`attempt_id`、`receipt_path`、`receipt_sha256`、`handoff_manifest_path`、`handoff_manifest_sha256`、`accepted_head_sha`、`acceptance_outcome`、`validation_intent_path`、`validation_intent_sha256`、`verifier_index_path`、`verifier_index_sha256`、`verifier_command_ids`、`created_at_utc`，并使用 exclusive-create/byte-identical 规则。上述四个 controller-only subcommand 只能由主控运行；executor 不得运行。acceptance 是 P02 的权威 predecessor evidence。

若 P01 receipt 被判 `REPAIR_REQUIRED` 或合法 `PAUSED_*`，P02 尚未存在，因此同一 bootstrap 脚本还必须提供：

```bash
python -B evaluation/e01/bootstrap/write_p01_control.py write-controller-disposition \
  --batch-id "$E01_BATCH_ID" --stage P01 --closed-attempt-id "$E01_ATTEMPT_ID" \
  --receipt "$E01_P01_RECEIPT" --receipt-sha256 "$E01_P01_RECEIPT_SHA256" \
  --controller-conclusion "$E01_CONTROLLER_CONCLUSION" \
  --authorized-next-attempt-id "$E01_NEXT_ATTEMPT_ID" \
  --resolution-evidence-ref "$E01_RESOLUTION_EVIDENCE_REF" \
  --out ".runtime/e01/$E01_BATCH_ID/control/controller/dispositions/P01/$E01_ATTEMPT_ID.json"
```

`--resolution-evidence-ref` 至少给一个；多项证据重复该参数。禁止让调用方编写 evidence index。每项必须是 repo-relative canonical path，已经由关闭 attempt 的 receipt/handoff、canonical controller verifier result 或明确的外部阻塞解除凭证锁定；writer 做 containment、重哈希、排序和去重，并派生 refs。它从 closed receipt/identity 派生 `logical_accepted_head_sha` 与 `closed_head_sha`，只接受连续 next attempt；NEW_AFTER_DISPOSITION 强制 accepted head 等于前者、working base/current HEAD 等于后者。`PAUSED_NO_PROGRESS` 非法；首次调用固定 created time并exclusive-create，恢复只允许 byte-identical。executor 不得自行生成或发现 disposition。

为避免 P02 在共同 CLI 完成前遇到合法阻塞时无法关闭 attempt，bootstrap 的 `init-stage-attempt`、`build-journal-payload`、`append-stage-journal`、`verify-stage-journal`、`record-executor-test`、`build-artifact-index`、`build-receipt-input`、`write-handoff`、`write-receipt` 和 `materialize-prior-index` 必须同时接受 P01 与 P02；P02 路径/plan/owner、非空 P01 predecessor index 和 `accepted_head_sha` 必须严格验证。`materialize-prior-index` 只接受主控显式传入的 P01 acceptance/receipt/handoff path+hash+attempt，输出恰一项 P01；不得扫描目录。bootstrap 不能为 P02 READY 实现业务 harness，但能用空/最小 artifact index 和带 block evidence 的 receipt input 原子产生合法 blocked/aborted handoff+receipt。共同 CLI 建成后 P02 READY receipt 必须用共同 CLI；bootstrap 文件仍不得被改写。

`verify_p01.py` 还必须实现 P02 入口所需的 `--verify-accepted-predecessor` 模式，并接受 `--acceptance`、`--acceptance-sha256`、`--receipt`、`--receipt-sha256`、`--handoff`、`--handoff-sha256`、`--attempt-id`、`--expected-stage P01`、`--batch-id`、`--accepted-head`、`--strict`。它逐字验证 canonical acceptance path、三个文件 hash、record 内 path/hash/attempt/head、合法 acceptance outcome 和 batch/stage；任何参数都不得通过扫描目录或 latest discovery 补齐。

## 9. 输出

```text
evaluation/e01/bootstrap/verify_p01.py
evaluation/e01/bootstrap/write_p01_control.py
evaluation/e01/bootstrap/schemas/stage_receipt.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/handoff_manifest.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/stage_attempt_identity.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/stage_dispatch.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/stage_journal_event.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_validation_intent.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_verifier_result.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_verifier_index.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/controller_disposition.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/artifact_index.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/receipt_write_input.bootstrap.v1.schema.json
evaluation/e01/bootstrap/schemas/executor_test_result.bootstrap.v1.schema.json
.runtime/e01/bootstrap/active_batch_seed.json
.runtime/e01/<batch_id>/control/batch_seed.json
evaluation/e01/frozen/audit/batch_identity.lock.json
evaluation/e01/frozen/audit/product_tree.lock.json
evaluation/e01/frozen/audit/source_manifest.lock.json
evaluation/e01/frozen/audit/annotation_inventory.lock.json
evaluation/e01/frozen/audit/historical_artifacts.lock.json
evaluation/e01/frozen/audit/upstream_capabilities.lock.json
evaluation/e01/frozen/audit/tool_reuse.lock.json
evaluation/e01/frozen/audit/protected_paths.lock.json
.runtime/e01/<batch_id>/audit/*.json
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/handoff_manifest.json
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/receipt.json
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/dispatches/*.json
.runtime/e01/<batch_id>/control/stages/P01/attempt-<NNN>/journal/events/*.json
.runtime/e01/<batch_id>/control/controller/validation/P01/attempt-<NNN>/{validation_intent.json,verifier_results/*.json,verifier_index.lock.json}
```

所有 JSON 使用 UTF-8、排序键、稳定换行；相同输入重复执行得到相同 bytes。时间戳只存在 batch seed、batch identity 与主控 validation/acceptance，不得进入 receipt、handoff 或内容寻址锁。

## 10. 测试与执行者自检

```bash
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --check-history --expected-samples 12 --expected-pages 85
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --check-annotations --expected-terms 107 --expected-page-decisions 53 --expected-drop-caps 4
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --check-product-purity --strict
PYTHONDONTWRITEBYTECODE=1 python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --check-tool-lock --strict
```

fixture tests必须覆盖：旧 baseline 路径被拒绝、额外 PDF 不会进入 source、历史固定路径之外的同 stem PDF 不会补位、legacy decisions 正确迁移、机器 review 不进入 gold、嵌套词条不去重、4/0/0 drop-cap branch authority、单独 `rg` 不足以判 unsupported；在正式 bootstrap 文件不存在时内嵌 pre-identity 可创建唯一 seed/identity/dispatch，正式实现逐字回验且不重写；active/immutable seed 两次 create 间崩溃只补同字节副本；NEW/NEW_AFTER_DISPOSITION/RESUME_OPEN 的双 HEAD 与 generation 规则、commit 后无 receipt 的 recovered head advance；已有 receipt 关闭 attempt；无 disposition 不能创建 next attempt；artifact/receipt inputs只能由producer生成；blocked/aborted next为null；P02 early blocked可由bootstrap合法闭环；validation intent时间稳定，非零/缺失/extra verifier不能seal，acceptance不能绕过sealed index。canonical publisher fixture 还必须在 Windows 冻结 `O_BINARY` 写入、2279-byte seed、零 `0x0D`、强制 file `fsync`、post-write byte verification 和 `directory_sync_mode=SKIPPED_UNSUPPORTED_WINDOWS`，并证明相同 bytes 可幂等复用、不同 bytes 仍触发 immutable collision；非 Windows 则验证 `FSYNCED` 或明确的 `SKIPPED_UNSUPPORTED_ERRNO_*`。

其中历史 fixture 必须改为：固定路径缺失即失败、同 stem 额外候选不能补位、mtime 改变不影响选择、固定文件 hash 漂移即失败、symlink/realpath 越界被拒绝。不得再实现“多候选中择一”。

## 11. 主控验收命令

主控独立运行：

```bash
export PYTHONDONTWRITEBYTECODE=1
: "${E01_VERIFY_TMP:?set E01_VERIFY_TMP to an existing temp directory outside the repo}"
E01_REPO_ROOT="$(git rev-parse --show-toplevel)"
E01_VERIFY_TMP_REAL="$(python -B -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$E01_VERIFY_TMP")"
case "$E01_VERIFY_TMP_REAL" in "$E01_REPO_ROOT"|"$E01_REPO_ROOT"/*) exit 64 ;; esac
export TMPDIR="$E01_VERIFY_TMP_REAL"
export XDG_CACHE_HOME="$E01_VERIFY_TMP_REAL/xdg-cache"
export UV_CACHE_DIR="$E01_VERIFY_TMP_REAL/uv-cache"
: "${E01_ACCEPTED_HEAD:?set the P01 logical predecessor/batch initial commit}"
: "${E01_BASE_SHA:?set the last dispatched working base}"
: "${E01_HEAD_SHA:?set E01_HEAD_SHA to the P01 receipt head commit}"
: "${E01_BATCH_ID:?set E01_BATCH_ID from the verified active batch seed}"
: "${E01_ATTEMPT_ID:?set E01_ATTEMPT_ID, for example attempt-001}"
case "$E01_ATTEMPT_ID" in attempt-[0-9][0-9][0-9]) ;; *) exit 64 ;; esac
git cat-file -e "${E01_BASE_SHA}^{commit}"
git cat-file -e "${E01_ACCEPTED_HEAD}^{commit}"
git cat-file -e "${E01_HEAD_SHA}^{commit}"
git merge-base --is-ancestor "$E01_ACCEPTED_HEAD" "$E01_BASE_SHA"
git merge-base --is-ancestor "$E01_BASE_SHA" "$E01_HEAD_SHA"
E01_P01_RECEIPT=".runtime/e01/$E01_BATCH_ID/control/stages/P01/$E01_ATTEMPT_ID/receipt.json"
E01_P01_HANDOFF=".runtime/e01/$E01_BATCH_ID/control/stages/P01/$E01_ATTEMPT_ID/handoff_manifest.json"
test -f "$E01_P01_RECEIPT"
test -f "$E01_P01_HANDOFF"
E01_VALIDATION_DIR=".runtime/e01/$E01_BATCH_ID/control/controller/validation/P01/$E01_ATTEMPT_ID"
# 先按 8.8 调 begin-controller-validation，随后五条分别通过
# record-controller-verifier 执行，command ID 与实际 argv 固定如下：
# p01_bootstrap_strict:
python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --strict --rehash-all
# p01_receipt_handoff_rehash:
python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --verify-receipt "$E01_P01_RECEIPT" --verify-handoff "$E01_P01_HANDOFF" --strict --rehash-all
# p01_git_diff_check:
git diff --check "$E01_ACCEPTED_HEAD..$E01_HEAD_SHA"
# p01_git_scope:
python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --check-git-scope --accepted-head "$E01_ACCEPTED_HEAD" --head "$E01_HEAD_SHA" --strict
# p01_protected_rehash:
python -B evaluation/e01/bootstrap/verify_p01.py --repo-root . --check-protected-paths --rehash-all --strict
```

上述裸命令只定义 `record-controller-verifier --` 后的实际 argv，不得绕过 wrapper 单独把成功写进 acceptance。`p01_git_scope` 同时保存 changed-path evidence 以及 verifier 前后 `git status --porcelain=v1 --untracked-files=all` 的 hash；changed tracked paths只能在 `evaluation/e01/bootstrap/**`、`evaluation/e01/frozen/audit/**`。`p01_protected_rehash` 核对产品、source、annotation、historical baseline hash 与 receipt 一致。五条 exit 0 后按 8.8 seal，再写 acceptance。

## 12. 阶段验收条件

- 12/85/5+7/source SHA 全通过；
- 12 份历史 PDF 一一唯一、可打开、页数匹配；
- annotation 重算为 73=9+64、24=16+8、107、53、4；
- 人工、机器草稿和派生 HTML authority 已分离；
- product tree 可追溯到可信 reference，当前产品 blob 无差异；
- upstream capability 和 tool strategy 无 unknown；
- 新 output root 不存在；
- 未触发 API、未读取或落盘密钥；
- pre-identity bootstrap 无仓库代码依赖且被正式实现 byte-preserving 回验；双 HEAD、dispatch generation、commit 后无 receipt 恢复均通过 fixture；
- bootstrap schema 自足且 receipt/handoff 通过 schema、containment、17 个 plan hash 和全 artifact 重哈希；artifact/receipt inputs有唯一producer，P02 early-block closure可执行；
- receipt、handoff、dispatch、journal、controller validation/acceptance、commit 和工作树符合主控合同。

输入身份/authority 失败使用 `BLOCKED_AUTHORITY`；计划存在多种会改变实验语义的解释使用 `BLOCKED_PLAN_AMBIGUITY`；实际文件/执行权限不足使用 `BLOCKED_PERMISSION`；控制协议破坏使用 `ABORTED_PROTOCOL`。主控分别映射为 `PAUSED_AUTHORITY`、`PAUSED_PLAN_AMBIGUITY`、`PAUSED_PERMISSION`、`PAUSED_PROTOCOL`，不得“先继续后补”或互相改码。

## 13. 提交与 receipt

建议提交主题：

```text
eval(e01): audit upstream corpus and evidence authority
```

receipt 和 handoff 写入 8.7 的精确 attempt 目录。仅 `READY_FOR_VALIDATION` 写 `next_stage_suggested=P02`；任一 `BLOCKED_*` 或 `ABORTED_PROTOCOL` 写 JSON `null`。写完后停止，不得开始构建 harness。
