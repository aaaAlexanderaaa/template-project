# 项目协作规范

本仓库遵循工程纪律模板（当前 `discipline_version` 见 `docs-policy.toml`），用来守住平实表达、唯一出处、清晰边界、真实运行验收与负责人决定权。

## 1. 优先级顺序

1. **数据安全与交付目标**：保护用户数据、凭据与破坏性边界，交付可实际运行的真实结果，不拿清单充当完工；不能因为机械照做局部检查项、顺手修杂活或做减法而丢掉原始目标。
2. **统一用语与唯一出处**：每个核心概念只用一个名字，每项状态值、阈值或对外承诺只保留一个唯一权威源文件。
3. **先用平实直接的中文、写清边界与拆分样式**：本项目的文档、规格、决策记录、产品自身命令行输出与报错文案（遵循 `docs/README.md#language-standard`）直接说明对象是什么、怎么工作、解决什么问题；模块规格 `owns` 认领的每个源码与样式文件开头都写 `# Role:` 职责头注释；样式按底层变量与组件目录隔离。
4. **按成熟度与协作模式分级的真实验收**：根据域阶段（`prototype` 0->0.1、`usable` 0.1->1、`stable` 1->N）及 `docs-policy.toml` 中的 `[collaboration]` 模式（`interactive` 交互或受 `charter.md` 约束的 `unattended` 无人值守）执行端到端验证。
5. **需求—决策—任务同步与活跃文档清理**：需求或方向变化时同步更新 `docs/sources.toml`、`docs/decisions/`、`docs/design/`、`docs/specs/` 与 `docs/work.toml`；已经被新方案取代的早期取舍和废弃规格及时清出活跃目录，历史细节留给 `git`。

## 2. 写代码前的三视角判断与主动补全

1. **执行者视角**：分清哪些是 `docs/sources.toml` 与当前规格里已定约束、哪些仍待负责人决策；已定约束直接执行。
2. **协作者视角**：先查外部已有方案再动笔（调研开源、闭源、大众、小众代表产品；已有方案足够好就直接建议采用），并按设计稳定度控制节奏。
3. **架构师视角**：先查所属域阶段（`docs/specs/<领域>/README.md`，默认值在 `docs-policy.toml`）并抓住**杠杆**——精力压在自身差异性上，借用成熟工具、公开数据或权威资料，不维护低配轮子也不留明显短板；面对口语需求主动补清运行逻辑与边界。

## 3. 按对象触发的强制动作

> 若本仓库未内置 `scripts/`、`docs/contracts/` 或 `.agents/skills/`（默认外置模式），直接从 `<模板路径>/scripts/read_rules.py --root . prepare --concern <主题>` 读取规则（缺少本地契约时会自动回退读取模板仓库原文），专业 Skill 从本机共享目录或模板仓库调用。

| 涉及对象或场景 | 必须执行的动作 |
|---|---|
| 宽泛、模糊或否定性需求（如“做一个 XX”“感觉不对”或“我都想要”） | 动手前先拆清目标、边界、约束、方向与分阶段清单（从零起步或高度模糊时加载 `problem-framing/SKILL.md`），先查外部先例并分清先后顺序与真实冲突（`read_rules.py prepare --concern governance`）。 |
| 调研陌生领域、补齐知识库内容或核查争议事实 | 加载 `deep-research/SKILL.md`（与 `research-and-access.md`）；先复用本项目或工作区已验证来源，沿官方文档、行业实践社区、公开 `SKILL.md` 仓库与本地常见问题多线查找，遇动态渲染页或 `403` 优先改用官方公开 API（绝不绕过访问限制），事实定案以一手原件为准。 |
| 任何人类或 AI 可读文本（文档、产品命令行与报错、界面文案） | 直接讲清对象是什么、怎么运行、解决什么问题；不造黑话、不混用冲突编号、不堆砌免责套话（见 `docs/README.md#language-standard`）。 |
| 系统与模块架构说明 | 写清五部分：定位与非目标、端到端运行逻辑（`mermaid`）、清晰接口与禁止耦合、唯一状态出处与硬约束、模块入口与自动校验（`read_rules.py prepare --concern architecture`）。 |
| 跨内存/数据库/API/DOM/URL/配置的共享状态 | 指定唯一权威出处，其余视图由它计算得到（`read_rules.py prepare --concern state`）。 |
| 产品方向、交互流程或 UI 界面方案（`docs/design/`） | 先运行 `read_rules.py prepare --concern frontend`（推导新界面或做前端走查时加载 `frontend-design-engineering/SKILL.md`）。真实业务或视觉方向取舍须附渲染预览或真实截图等负责人确认（`blocked`）；专业交互细节与 WCAG 2.2 AA、URL 状态同步等工程底线由 Agent 直接落地并截屏检查。 |
| 为读者组织信息（文档结构、导航、界面内容、知识或参考内容） | 先运行 `read_rules.py prepare --concern information`（搭建复杂知识网络或多视角数据探索时加载 `information-architecture/SKILL.md`）。从读者任务出发，结论先行。 |
| 新增文件、源码或样式膨胀 | 先运行 `read_rules.py prepare --concern architecture`（样式另加 `--concern css`）。规格 `owns` 认领的源码与样式文件开头写 `# Role:` 头注释；超出 `docs-policy.toml` 行数预算提醒值时按职责判断是否拆分。 |
| 影响项目方向的新要求、权衡决策或变更 | 先运行 `read_rules.py prepare --concern governance --concern lineage`。专业细节由 Agent 承担；确需请示方向取舍时先交代现状并讲清真实业务得失。实质性原话记入 `docs/sources.toml`，跨模块原话只挂在对应 ADR 的 `sources` 与 `affects` 下。 |
| 任务执行、审查节奏或无人值守模式 | 先运行 `read_rules.py prepare --concern verification`。按领域阶段和 `[collaboration]` 模式走通真实运行验收（`unattended` 不越出 `charter.md`）；何时做 `/grill` 由负责人决定。 |
| 独立评审与整体验收 | 加载 `grill/SKILL.md` 并运行 `read_rules.py prepare --concern review`。评审方在没看过作者解释的全新上下文中开放审查，只报告发现，状态由负责人决定。 |
| 纪律接入或版本同步升级 | 先运行 `read_rules.py prepare --concern onboarding`。升级用 `python3 <模板路径>/scripts/project.py init --target . --sync`，再按 `docs/guides/release-notes.md`（本仓副本或 `<模板路径>` 原文）处理新版本说明。本仓库自有文件保持不动。 |

## 4. 防偷懒与防失真红线

- **必须走通真实执行路径与行为验收**：用真实命令行、服务或界面跑通检验，不只靠 mock 单元测试。
- **独立评审必须开放、不受作者解释影响且逐项复验**：禁止预先把评审员限死在局部代码清单里，禁止塞入作者辩解词，禁止跳过全局一致性/架构审查，禁止未送回原评审方复验就宣称整改完成。
- **严禁把未批准设计当成默认同意，也严禁把专业细节推成假选择题**：涉及产品定位、视觉气质或真实流程取舍时，附渲染预览或真实截图并在 `docs/work.toml` 标记 `blocked` 等负责人明确确认；有明确专业更优解的交互细节、排版与无障碍修复直接落地，并在交付前截屏肉眼审视。
- **已授权任务一次交付到位**：完整完成实现、集成与校验，不半途甩出待办清单让负责人收尾。

## 5. 常用导航、身份确认与校验命令

如果本仓库未内置 `scripts/`（默认外置模式），直接通过 `<模板路径>/scripts/<脚本>.py --root . ...` 运行同类命令：

- 修改不熟悉文件前加载上下文：`python3 scripts/project.py context <路径或编号>`
- 查看项目状态、目录分工与阻塞项：`python3 scripts/project.py status`（`python3 scripts/project.py serve` 以本地网页显示同样的信息）
- 按主题读取规范（外置模式自动回退读取模板仓库契约）：`python3 scripts/read_rules.py prepare --concern <主题>`
- 确认 `docs-policy.toml` 中保留 `identity = "product"` 而非模板身份。
- 提交前运行测试与规范校验：

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/check_docs.py   # 项目稳定后可在 CI 加 --strict：非提醒类建议会阻断检查，行数预算与措辞提醒不阻断构建
```
