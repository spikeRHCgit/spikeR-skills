---
name: to-dsh
description: "Dispatch a task to DeepSeek Harness (DSH) and read its report back without the user copy-pasting anything. Use when a task should be implemented by the other agent instead of by you (code changes, running commands, verification), or when the user says 让 dsh 干 / 派给 dsh / 交给 dsh 做 / 让 dsh 汇报 / ask dsh to do it. Commands: dsh-relay send, dsh-relay wait, dsh-relay report (skill name: to-dsh)."
---

# to-dsh — 让 DSH 施工，直接拿回汇报

这个技能（to-dsh）把任务交给 `dsh-relay` 命令完成。`dsh-relay` 是 PATH 上的本地命令，它把任务写进 DSH 客户端的桥接插件；DSH 在目标项目目录里真实施工，结束后把汇报写回任务目录，并打印到你的 stdout。

- **你 = master**：面对用户、定方向、写任务单、验收。
- **DSH = worker**：施工、验证、汇报。它看不到用户，不能问用户问题。

被派出去的会话**就在 DSH 客户端里**（出现在对应工作区的会话列表中），用户可以点进去看它做到哪一步，必要时直接接管对话。这正是这条通道的用意：不再由用户手动转述。

## 两步走（推荐）

Bash:

```bash
job=$(dsh-relay send --thread myproj --dir /path/to/project - <<'TASK'
目标：把 /path/to/project 里的 X 改成 Y
范围：只改 src/x.ts
完成标准：pnpm test 通过，且 X 的输出为 Y
TASK
)
dsh-relay wait "$job" --timeout 100
```

PowerShell:

```powershell
$job = @"
目标：把 X 改成 Y
完成标准：pnpm test 通过
"@ | dsh-relay send --thread myproj --dir C:\path\to\project - | Select-Object -Last 1
dsh-relay wait $job --timeout 100
```

- `send` 不带 `--wait` 时 stdout **只有 jobId**。
- `wait` 退出码 `3` = 还在跑，再调一次同样的 `wait`；单次不要超过 shell 工具超时（保守 100 秒）。任务在 DSH 客户端里独立运行，超时不会杀掉它。
- 想一条命令等到结束：`dsh-relay send --thread t --dir d --wait 900 - < task.md`（只在你能接受长时间阻塞时用）。

任务文本**用 stdin 传**（`-`），不要拼进命令行参数：引号、`$`、反引号、中文、多行都不会出问题。

## 任务单怎么写

DSH 看不到你这一侧的聊天记录，任务单必须自洽：

```
目标：一句话说清要达成什么。
范围：允许改哪些文件/目录；明确不许碰的部分。
完成标准：可验证的判据（跑什么命令、看什么输出、比什么值）。
边界：不要顺手重构、不要改无关格式、不要自行 git commit。
汇报：Done/Blocked/Partial → Changes（文件:行）→ Verification → Not done → Decisions needed。
```

完成标准写成可执行断言，是最省往返的一步。模糊的任务单会让 DSH 猜，猜错就要返工。

## 读汇报与验收

汇报是陈述，不是证明，**验收责任在你**：

- `Changes` 里列的文件，关键路径自己看（`git diff`、`git status`）。
- `Verification` 写 "not verified" 的就是没验证；影响结论时补一次。
- `Decisions needed` 非空 → 先和用户对齐再派下一单。
- 报告文件永远在 `~/.dsh/relay/jobs/<jobId>/report.md`（UTF-8）。控制台若把中文显示成乱码，直接读这个文件，或 `dsh-relay report <jobId>`。

## 退出码与应对

| 退出码 | 含义 | 你该做什么 |
| --- | --- | --- |
| 0 | 完成（含 done_truncated，输出被截断） | 读汇报，验收 |
| 1 | 通道/环境错误 | 读 stderr，跑 `dsh-relay doctor`，必要时告诉用户 |
| 2 | 用法错误 | 修命令 |
| 3 | 还在跑 | 再 `wait` 一次 |
| 4 | 该线程忙 | 先 `wait`，不要并发派单到同一线程 |
| 5 | 任务失败 | 读 stdout 的失败原因，决定补单还是上报用户 |
| 6 | 被中断 / 用户介入 / 宿主重启后失联 | **不要自动重试**。看报告和 `events.jsonl`，向用户说明现状，由用户决定继续、重派或放弃 |
| 7 | 已取消 | 确认取消意图，不要重发同一任务 |

退出码 6 的三种情况都要当作"人已经参与进来"处理：用户可以接着在客户端里和那个会话聊，也可以让你 `dsh-relay reset --thread <名>` 后开新会话重派。

## 其它命令

```bash
dsh-relay status [<jobId>] [--thread <名>]     # 正在跑什么、跑到哪
dsh-relay list -n 10 [--thread <名>]           # 最近任务及状态
dsh-relay threads                              # 线程、目录、会话、最近任务
dsh-relay log <jobId> [--tail 30]              # 事件流：排队/开始/工具调用/结束
dsh-relay cancel <jobId>                       # 取消（等待方拿到 7）
dsh-relay reset --thread <名>                  # 丢弃线程记忆，下次派单开新会话
dsh-relay workspace delete --dir <路径> --yes  # 连测试工作区一起清掉
dsh-relay doctor                               # 命令、任务目录、桥接是否在线
```

## 线程与工作区

- 一个项目一个线程；`--thread` 省略时取目录名。同一线程的任务共用一段 DSH 会话记忆，所以后续任务单可以只说增量。
- 线程钉在第一次派单的目录上；`--dir` 省略时沿用该线程已有目录，不会串项目。
- 目标目录已有 DSH 工作区时直接复用，**不会重复创建**；没有时才新建。
- `--preset` 默认 `danger-full-access`；线程有历史时沿用该线程上次的预设。

## 什么时候不要用

- 一两步就能自己答或自己看的问题：直接做。首单有一次预热（约 10–40 秒）。
- 需要用户边看边决策的探索：那是你的事，不是 worker 的。
- 同一线程并发派单：会被拒绝（退出码 4）。

## 桥接不在线时

任务会进入队列，等 DSH 客户端打开后自动执行（`send` 会提示 queued）。想立刻失败而不是排队：加 `--require-bridge`。

`--offline` 是降级路径：用 `dsh headless` 跑一个会话，**不会出现在 DSH 客户端里**，只在客户端无法使用时、或用户明确要求离线执行时才用。
