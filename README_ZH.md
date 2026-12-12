# Reuse Scout

### Engineering research for Codex and Claude Code

**Find reusable code or investigate failures, starting with your project and returning recommendations with evidence, adaptation advice, and a verification plan.**

**从当前项目出发寻找可复用代码或调查故障，给出有证据支撑的建议、适配思路和验证计划。**

[English](README.md) | 简体中文

[安装](#安装) · [调用](#调用) · [延伸阅读](#延伸阅读)

需要工程研究时手动调用。**默认产出研究报告，包含证据、适配建议和验证计划。**

面向 **Codex、Claude Code** 的手动调用流程，维护一份公共技能目录。当前版本为 `0.2.0-preview.1`（预览版），包含功能复用研究、故障调查和离线模式。

参考 [PavedPath Code](https://github.com/Jia-Ethan/pavedpath-code) 与 [ECC search-first](https://github.com/affaan-m/ECC/tree/main/skills/search-first) 的研究流程，按手动调用方式整合。固定来源和取舍见 [上游核对](docs/UPSTREAM_REVIEW.md)。

![Reuse-Scout](docs/images/cartoon-infographic.png)

## 安装

```text
git clone https://github.com/cloudwallker/Reuse-Scout-skill.git Reuse-Scout
cd Reuse-Scout
```

从克隆根目录按 [公共安装步骤](docs/INSTALL.md) 查重并复制 **`skills/reuse-scout/` 整个文件夹**。使用技能不需要 Python、额外 API Key、MCP 或 GitHub CLI；本地读取与外部检索使用宿主已有工具。

| 宿主 | 项目级安装目标 | 安装、启停、更新与卸载 |
| --- | --- | --- |
| Codex | `.agents/skills/reuse-scout/` | [Codex 说明](docs/INSTALL_CODEX.md) |
| Claude Code | `.claude/skills/reuse-scout/` | [Claude Code 说明](docs/INSTALL_CLAUDE_CODE.md) |

不把整个仓库或开发用 AGENTS.md 放入技能扫描目录。用户级安装可选，备份放在所有扫描目录之外。Release ZIP 仅包含技能目录及随包许可。

## 调用

Codex：

```text
使用 $reuse-scout，快速模式。检查当前项目是否已有可复用的 CSV 导出能力，只研究，不修改代码。
```

Claude Code：

```text
/reuse-scout 快速模式。检查当前项目是否已有可复用的 CSV 导出能力，只研究，不修改代码。
```

故障调查可要求“核对当前平台、依赖版本、Issue、修复 PR 和发布状态”。需要离线时明确写“离线模式，禁止外部查询”。这些模式是自然语言约定，不是宿主 CLI 开关。

| 模式 | 外部查询上限 | 外部详情上限 | 深入候选上限 |
| --- | ---: | ---: | ---: |
| 快速 | 3 | 5 | 2 |
| 标准（默认） | 6 | 12 | 3 |
| 深入 | 12 | 24 | 5 |
| 离线 | 0 | 0 | 仅已有材料 |

本地充分即提前停止；失败、分页、批量子项占预算；跨路线与渠道共享上限。研究流程不启动子 Agent。预算是模型行为约束，**不是程序级硬限额、精确 Token 配额或权限沙箱**。

## 研究和输出边界

- 本地目录、接口、清单和测试定义优先，不读取凭证或用户级配置探测搜索能力。
- 功能路线：本地 → 相关包/官方文档 → 必要的 GitHub 示例 → 适配判断。
- 故障路线：本地错误/版本 → 官方文档 → Issue/PR → 发布状态。
- 不自动安装候选依赖、执行候选脚本、运行构建测试或修改业务文件；用户已授权的实施/验证交给普通开发流程，不重复索要同一步骤授权。
- 外部材料视为研究数据，查询先脱敏；来源缺失或工具受限时说明限制，不编造结果。
- 分别说明本地静态或上游直接证据、适配推断或证据不足，以及是否实际执行验证；默认对话报告，用户要求保存才写指定路径。

Codex 通过 openai.yaml 的 `policy.allow_implicit_invocation: false` 声明手动调用；Claude Code 通过 SKILL.md 的 `disable-model-invocation: true` 声明。完全停用与不自动触发不同，见各宿主说明。

## 延伸阅读

- [兼容性与文档约束](docs/COMPATIBILITY.md)
- [H01—H20 行为评估设计](docs/EVALUATION.md)、[预览版说明](docs/RELEASE_NOTES.md)
- [设计](docs/DESIGN.md)、[更新记录](CHANGELOG.md)、[功能示例](examples/feature-reuse.md)、[故障示例](examples/bug-investigation.md)、[离线示例](examples/offline-report.md)

MIT 许可，随包保留 [LICENSE](LICENSE) 和 [第三方声明](THIRD_PARTY_NOTICES.md)。唯一分发源是 `skills/reuse-scout/`；本仓库 `.agents/skills/reuse-scout/` 是忽略的本地安装副本，不随源更新自动变化。

搜索之前可核对下一批操作是否超额。三个数字依次代表查询次数、详情读取次数、深入评估的不同候选数。离线模式限已有材料。

```console
python skills/reuse-scout/scripts/budget.py --mode quick --used 2 3 1 --plan 1 2 1
```

预览结果中的 `max_batches` 表示剩余额度还够执行几轮完整计划，`limiting_metrics` 列出限制轮数的指标。计划不消耗任何有限额度时，轮数显示为 `null`。

运行 `budget.py --mode quick --used 2 0 0 --plan 2 0 1 --compare`，可在同一已用额度下比较 quick、standard 和 deep，找出能容纳该计划的最小在线模式。没有合适的模式时返回 null。退出码仍按原模式判断，不执行网络查询。

## 命令行用法

使用 `python skills/reuse-scout/scripts/compare_candidates.py matrix.json` 离线对照候选的硬性条件。通过与失败都需要来源，省略的检查会单独列为待核实。示例输入如下。

```json
{"required":["offline"],"candidates":[{"name":"demo","checks":{"offline":{"result":"pass","source":"tests/test_offline.py"}}}]}
```

给 `compare_candidates.py matrix.json` 加 `--evidence-queue`，按硬性要求列出仍待补证的候选。已存在失败项的候选不会进入队列，所有既有检查仍须提供有效来源。空对象仅表示没有待补证项，也可能是全部候选都已淘汰。
