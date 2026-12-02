# 工程纪律模板仓库（template-project）

> **English version**: [README.md](README.md)

`template-project` 是一套面向人机协作编程的**工程纪律模板**（当前版本号见 [docs-policy.toml](docs-policy.toml) 的 `discipline_version`）。仓库的核心产品是可直接迁移到任意新旧软件项目中的工程规则、架构边界规范、设计审批门禁、独立评审流程与起步模板，用来按项目阶段加速并增强 AI 协作，主动补齐成熟工程实践，让持续成长的代码库保持清晰、模块化、可追溯，并始终对齐负责人的真实意图。

`scripts/` 下的 Python 检查脚本与本地网页概览（`project.py serve`）是**通用辅助工具**，用来确定性校验文档链路与静态边界、提醒文件体积预算，并把这套纪律稳定落盘到下游项目。

## 这套模板能为项目带来什么

1. **清晰的顶层协作规则（[AGENTS.md](AGENTS.md)）**：明确优先级顺序、写代码前的三视角判断、按对象触发的强制动作，以及防止偷工减料的红线。
2. **五要素架构说明与模块化契约（[docs/contracts/](docs/contracts/README.md)）**：要求系统与模块说明写清定位与边界、端到端运行/控制逻辑（`mermaid`）、清晰接口与禁止耦合、唯一状态真源与硬约束、模块入口与自动校验，并使用平实直接的表达（[docs/README.md](docs/README.md#language-standard)）。
3. **可追溯的需求—决策—任务链路（[docs/sources.toml](docs/sources.toml)、[docs/work.toml](docs/work.toml)）**：将项目负责人原话（`SRC-*`）、架构决策（`ADR-*`）、设计稿（`docs/design/`）、模块规格（`docs/specs/`）与任务单（`T-*`）双向关联；涉及真实业务与视觉气质取舍时附渲染预览/真实截图交由负责人拍板，专业工程与交互细节由 Agent 直接落地。
4. **以读者为中心的信息组织与前端设计/工程双轮规范（[information-organization.md](docs/contracts/information-organization.md)、[frontend-and-visual-discipline.md](docs/contracts/frontend-and-visual-discipline.md)）**：文档、界面与知识内容按读者的任务来组织；前端工作明确区分随业务对象、连续操作与目标设备推导的**前端设计**（`docs/design/DESIGN.md` 与轻量 `surface-spec`）和跨风格强制的**前端工程底线**（WCAG 2.2 AA、URL 状态同步、成熟交互原语、表单与异步防呆、弹性样式与零抖动）。
5. **开放且闭环的独立评审机制（[docs/guides/grill.md](docs/guides/grill.md)、[templates/independent-review.md](templates/independent-review.md)）**：独立评审必须在全新隔离上下文中开展，不向评审方提供作者的解释，先做不设限的全局架构/一致性/可用性检查，涉及覆盖面与时效时先列预期清单再对照、时效以评审时检索到的带日期来源为准，整改后送回原评审方复验闭环。
6. **不失真的下游迁移模板（[templates/](templates/README.md)、[.agents/skills/](.agents/skills/onboard-discipline/SKILL.md)）**：在新建（`init`）与接入（`onboard`）时保留完整核心纪律，同时彻底剥离本模板内部子系统的名称。

## 当前状态与待负责人决定的事项

任务状态只记录在 [docs/work.toml](docs/work.toml)，本文件不重复抄写。运行 `python3 scripts/project.py status` 可查看各领域进度、等待负责人验收的任务和未解决的阻塞问题；网页概览（`python3 scripts/project.py serve`）的“导览”页显示同一份清单。

## 快速开始

### 1. 基于本模板新建产品仓库

```bash
# 默认精简起步（只落 AGENTS.md + 极简 docs-policy.toml，脚本外置通过 --root 调用）：
python3 scripts/project.py init --target /path/to/new-repo --name "我的项目" --lang zh
# 需要多模块完整骨架加 --full；仅在独立 CI 需要仓内脚本时加 --self-contained：
python3 scripts/project.py init --target /path/to/new-repo --name "我的项目" --lang zh --full --self-contained
```

### 2. 为现有仓库接入或升级工程纪律

```bash
python3 scripts/read_rules.py onboard --target /path/to/existing-repo
# 无需往目标仓复制脚本，直接从外部校验：
python3 scripts/check_docs.py --root /path/to/existing-repo
# 已接入的仓库升级到新版本：
python3 scripts/project.py init --target /path/to/existing-repo --sync
```

### 3. 本地校验与状态查看

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/check_docs.py --strict
python3 scripts/project.py status
```

## 核心入口文件

| 文件 | 作用 |
|---|---|
| [AGENTS.md](AGENTS.md) | 每次会话首先遵守的工作协议与防偷懒红线 |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 仓库定位、核心运行/评审闭环逻辑、硬约束与状态归属、四大子系统及迁移路径 |
| [docs-policy.toml](docs-policy.toml) | `discipline_version`、文件体积预算提醒值（`max_source_lines`、`max_style_lines`）与评审间隔策略 |
| [docs/README.md](docs/README.md) | 文档目录总索引、平实语言标准与改前加载指南 |
| [docs/design/perspective-web.md](docs/design/perspective-web.md) | 本仓库自带本地四视图网页概览（`project.py serve`）的界面规格说明 |
| [templates/README.md](templates/README.md) | 迁移到下游项目时使用的起步模板清单 |
| [.agents/skills/clean-chatgpt-flavor/SKILL.md](.agents/skills/clean-chatgpt-flavor/SKILL.md) | 可选独立自包含附加技能（**Clean ChatGPT Flavor**，独立分发仓库：[clean-chatgpt-flavor](https://github.com/aaaAlexanderaaa/clean-chatgpt-flavor)）：专门对抗 ChatGPT 式过度防御生成；默认直接清理文档与文案里的免责叠甲和自证材料，对代码层的无意义 SHA-256 校验、防审计字段、LLM payload 污染与冗余校验流水线先统计汇报、确认后再治理；可直接调用或整目录复制到任意仓库 / `~/.codex/skills/` |
| [.agents/skills/deep-research/SKILL.md](.agents/skills/deep-research/SKILL.md) | 随 `init` / `--sync` 同步下发的可移植按需技能（**深度研究与可复用信源发现**）：先复用本项目与工作区既有已验来源，再沿权威库、活人社区、公开 `SKILL.md` 仓库与本土口语摩擦四线拓荒；遇 JS 壳或 `403` 优先切官方公开 API（绝不绕过门禁），区分线索发现权重与事实定案权重，交付清晰心智模型并按复用半径分级沉淀新来源 |
| [.agents/skills/frontend-design-engineering/SKILL.md](.agents/skills/frontend-design-engineering/SKILL.md) | 随 `init` / `--sync` 同步下发的可移植按需技能（**前端设计与工程**）：串联从业务实体与高频动作推导项目 `DESIGN.md` / 页面规格的设计流程，以及覆盖 URL 状态同步、成熟无头原语、表单与异步防呆、跨视口真浏览器审计的前端工程底线 |
| [.agents/skills/information-architecture/SKILL.md](.agents/skills/information-architecture/SKILL.md) | 随 `init` / `--sync` 同步下发的可移植按需技能（**信息架构**）：面向复杂知识库、多视角数据探索与大型文档体系，先做外部产品调研、定位差异性与借力把关，按最易理解原则选择带引注短文、借力对照表或爆炸图，并保证各切面共用同一套对象体系 |
| [.agents/skills/plain-chinese-writing/SKILL.md](.agents/skills/plain-chinese-writing/SKILL.md) | 可选独立按需技能（**平实中文写作**）：按正面写作标准、整段重写与单次无分值诊断纪律撰写或润色自然现代汉语，不依赖容易诱发反向强化和应试换词的负面禁词表 |
| [.agents/skills/problem-framing/SKILL.md](.agents/skills/problem-framing/SKILL.md) | 随 `init` / `--sync` 同步下发的可移植按需技能（**需求界定与问题拆解**）：在动手前将宽泛、模糊或否定性需求翻译为清晰的目标、边界、约束、方向与分阶段清单，涵盖外部先例调研、面向不确定/否定反馈的克制经验采样与概括收敛，以及“我都想要”时的排期与冲突拆分 |
