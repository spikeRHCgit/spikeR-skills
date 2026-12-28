# spikeR Skills

一组面向编程学习和工程协作的中文 Agent Skills。可以按需安装，用来读懂源码、整理 Obsidian 笔记、复盘工程任务、改进 Skill，或把任务交给 DeepSeek Harness 执行。

## 选择技能

点击技能名可查看完整说明。最后一列的示例可以直接发给 Agent。

| 技能 | 适用场景 | 示例 |
| --- | --- | --- |
| [teach](teach/SKILL.md) | 只读讲解代码、系统学习技术主题、接续上次课程 | 用 teach 讲讲这个函数为什么要接收一个回调，举个调用例子。 |
| [obsidian-notes](obsidian-notes/SKILL.md) | 在明确授权后查重、整理笔记、维护索引和学习进度 | 用 obsidian-notes 把刚才关于回调的例子补进已有的 Python 笔记，只更新相关章节。 |
| [retrospective](retrospective/SKILL.md) | 根据提交、日志或审查记录找出返工原因和可复用的做法 | 用 retrospective 复盘这两轮返工。最早在哪一步能发现遗漏？下次怎么验证？ |
| [skill-design](skill-design/SKILL.md) | 创建、审查或精简 Skill，排查误触发和职责重叠 | 用 skill-design 检查这两个技能为什么会同时触发，先给建议。 |
| [to-dsh](to-dsh/SKILL.md) | 将任务派给 DeepSeek Harness（DSH），等待执行并取回报告 | 用 to-dsh 让 DSH 在当前项目运行单元测试，汇报失败用例，不改源码。 |

## 安装到 Codex

准备好 Git、Node.js 和随 npm 提供的 `npx`，并确认当前环境有权读取该 GitHub 仓库。

第一次使用可以只安装 `teach`。加上 `-g` 后，同一用户的各个项目都能使用它。

```sh
npx skills add spikeRHCgit/spikeR-skills -g -a codex --skill teach
```

想一次选择多个技能，可以运行下面的命令，按提示勾选。

```sh
npx skills add spikeRHCgit/spikeR-skills -g -a codex
```

只想在当前项目使用时，进入目标项目目录，将 `-g` 换成 `-p`。如果已经克隆了本仓库，也可以在仓库根目录用 `.` 代替 `spikeRHCgit/spikeR-skills`。

## 验证安装

查看 Codex 可用的全局技能，确认列表包含刚才选中的名称。检查项目级安装时，在目标项目目录执行同一命令并去掉 `-g`。

```sh
npx skills ls -g -a codex
```

如果安装了 `teach`，可以在 Codex 新会话里试一句。

> 请用 teach 解释 Python 里为什么 `items.sort()` 的返回值是 `None`，再用同一组数据演示 `sorted(items)`。

预期会看到原列表和返回值的对比。这个例子无需访问 Obsidian，整个讲解过程也不会修改文件。

## 使用个人环境时的准备

- **Obsidian**　`obsidian-notes` 和 `teach` 的续讲功能引用了作者本机的 Windows 知识库路径。换用自己的仓库前，请先核对相关 `SKILL.md` 中的根目录和排除目录。只想听讲时用 `teach`，需要保存时再明确指定要写入的内容和范围。
- **DeepSeek Harness**　使用 `to-dsh` 前需另行配置 DSH 客户端、桥接插件和 `dsh-relay` 命令。可先运行 `dsh-relay doctor` 检查连接。DSH 会在目标项目中实际执行任务，派发时请写清工作目录、允许修改的范围和验证要求。

## 维护技能

每个技能都以独立目录中的 `SKILL.md` 为入口。新增或重命名技能后，在仓库根目录运行以下命令，核对列出的名称和描述，并同步更新上表。该命令只列出技能，不执行安装。

```sh
npx skills add . --list
```
