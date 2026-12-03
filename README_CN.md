# 工程纪律模板仓库（template-project）

> **English version**: [README.md](README.md)

`template-project` 是一套面向人机协作编程的**工程纪律模板**（当前版本号见 [docs-policy.toml](docs-policy.toml) 的 `discipline_version`）。仓库的核心产品是可直接迁移到任意软件项目中的协作约定、架构边界规范、设计拍板规则、按需专业技能与独立评审流程，用来让持续演进的代码库保持清晰、可追溯，并始终对齐负责人的真实目标。

`scripts/` 下的 Python 检查脚本与本地网页概览（`project.py serve`）是**通用辅助工具**，用来确定性校验文档链接、单一真源与模块边界，提醒文件体积预算，并支持从外部 `--root` 直接检查目标仓库。

## 这套模板解决什么问题

1. **清晰的顶层协作规则（[AGENTS.md](AGENTS.md)）**：明确优先级顺序、动手前的三视角判断、按场景触发的规则以及防偷懒红线。
2. **五部分架构说明与活跃文档清理（[docs/contracts/](docs/contracts/README.md)）**：写清定位与非目标、运行逻辑图、接口边界与禁止耦合、唯一状态真源与校验方式；活跃文档只保留今天仍生效的内容，已被取代的早期取舍退给 `git` 历史；坚持平实直接的中文表达（[docs/README.md](docs/README.md#language-standard)）。
3. **可追溯的需求—决策—任务链路（[docs/sources.toml](docs/sources.toml)、[docs/work.toml](docs/work.toml)）**：将负责人原话（`SRC-*`）、架构决策（`ADR-*`）、设计说明（`docs/design/`）、模块规格（`docs/specs/`）与任务单（`T-*`）关联起来；真正涉及产品方向或视觉气质取舍时附渲染预览/真实截图由负责人拍板，专业工程与交互细节由 Agent 直接落地。
4. **以读者为中心的信息组织与前端规范（[information-organization.md](docs/contracts/information-organization.md)、[frontend-and-visual-discipline.md](docs/contracts/frontend-and-visual-discipline.md)）**：文档、界面和知识内容围绕读者任务来组织；前端工作区分随业务推导的设计方案（`docs/design/DESIGN.md` 与单页规格）和每个项目都必须达标的工程底线（WCAG 2.2 AA、URL 状态同步、原生浏览器与无障碍基础组件、表单与异步状态保护、零悬停位移和真浏览器走查）。
5. **开放且闭环的独立评审（[docs/guides/grill.md](docs/guides/grill.md)、[templates/independent-review.md](templates/independent-review.md)）**：在全新隔离上下文中开展评审、不向评审方提供作者解释，先做开放性的整体架构、一致性与工作区冗余检查，整改后再送回原评审方复验闭环。
6. **按项目实际复杂度起步、扩展与精简（[docs/guides/onboarding.md](docs/guides/onboarding.md)、[templates/](templates/README.md)）**：默认精简起步且脚本留在仓外（通过 `--root` 运行），需要多模块文档或独立 CI 时再按需扩展，重构变简单后可无报错撤回多余文件。

## 当前状态与待负责人决定的事项

任务状态只记录在 [docs/work.toml](docs/work.toml)。运行 `python3 scripts/project.py status` 可查看待负责人拍板的阻塞项、等待验收的任务清单、各业务域进度与评审累计；运行 `python3 scripts/project.py serve` 可在本地网页中查看同一份信息。

## 快速开始与接入模式

| 初始化模式 | 往目标仓库写入什么 | 适用场景 |
|---|---|---|
| **默认精简（`init`）** | 仅写入精简 `AGENTS.md`、极简 `docs-policy.toml`（空目录补 3 行 `README.md`） | 小工具、单模块应用、刚起步的新项目；校验和查看通过 `--root` 从本模板运行 |
| **多模块骨架（`--full`）** | 补充 `ARCHITECTURE.md`、`docs/README.md`、`docs/sources.toml`、`docs/work.toml`、`architecture-rules.toml`（自动保留已有项目名、语言和阶段） | 长出多个耦合模块、需要跨会话长期记录决策与进度的项目 |
| **独立 CI 自包含（`--self-contained`）** | 复制无界面检查脚本（不含本地网页前端）、`docs/contracts/`、`docs/guides/` 与匹配的模板和技能 | 必须脱离本机模板仓库单独运行 CI 的仓库 |
| **按需附加（`--with-web` / `--skills`）** | `--with-web` 配合 `--self-contained` 一并复制本地网页前端；`--skills a,b` 单独复制指定技能目录而不复制脚本 | 目标仓需要离线自包含网页概览，或只想引入一两个专业技能 |

```bash
# 1. 新建项目（默认精简起步，脚本留在仓外）：
python3 scripts/project.py init --target /path/to/new-repo --name "我的项目" --lang zh

# 2. 不往业务仓复制脚本，直接从外部校验、看状态或按主题读取规范：
python3 scripts/check_docs.py --root /path/to/new-repo
python3 scripts/project.py --root /path/to/new-repo status
python3 scripts/read_rules.py --root /path/to/new-repo prepare --concern architecture

# 3. 以后项目长大了再扩展多模块骨架；存量仓库先盘点再接入或同步升级：
python3 scripts/project.py init --target /path/to/new-repo --full
python3 scripts/read_rules.py onboard --target /path/to/existing-repo
python3 scripts/project.py init --target /path/to/existing-repo --sync
```

如果项目重构精简，直接删除不再需要的 `docs/specs/`、`[adoption]` 配置或仓内 `scripts/` 即可；外部 `--root` 检查和 `--sync` 会自动适配，不会把删掉的文件重新塞回去。

### 本地校验本仓库

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/check_docs.py --strict
python3 scripts/project.py status
```

## 核心入口文件与按需技能

| 文件 | 作用 |
|---|---|
| [AGENTS.md](AGENTS.md) | 每次会话首先遵守的工作协议与防偷懒红线 |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 仓库定位、运行与评审闭环、硬约束、状态归属、子系统分工与迁移路径 |
| [docs-policy.toml](docs-policy.toml) | `discipline_version`、文件行数预算提醒值与评审间隔策略 |
| [docs/README.md](docs/README.md) | 文档总索引、平实语言标准与改前读取方法 |
| [docs/contracts/README.md](docs/contracts/README.md) | 工程规范契约清单（一类问题一份文件） |
| [docs/guides/onboarding.md](docs/guides/onboarding.md) | 新旧项目接入、扩展、精简与 `--sync` 升级操作手册 |
| [docs/guides/release-notes.md](docs/guides/release-notes.md) | 供下游采用仓库对照处理的历次版本升级说明 |
| [templates/README.md](templates/README.md) | 精简起步与多模块起步模板清单 |
| [.agents/skills/problem-framing/SKILL.md](.agents/skills/problem-framing/SKILL.md) | 按需技能（需随仓分发时用 `--self-contained` 或 `--skills`）：动手前将模糊或否定性需求拆清为目标、边界、约束、方向与分阶段计划，先做外部先例调研并用有限对比概括收敛 |
| [.agents/skills/deep-research/SKILL.md](.agents/skills/deep-research/SKILL.md) | 按需技能（`--self-contained` / `--skills`）：先复用已有可信来源，再从官方文档、从业者社区、公开 `SKILL.md` 仓库与本地常见问题多线核查；遇动态渲染页或 `403` 优先改用官方公开 API，定案以一手原件为准 |
| [.agents/skills/frontend-design-engineering/SKILL.md](.agents/skills/frontend-design-engineering/SKILL.md) | 按需技能（含 UI 仓 `--self-contained` 或 `--skills`）：涵盖从业务实体与高频动作推导 `DESIGN.md` / 单页规格的设计步骤，以及 URL 状态同步、无障碍基础组件、表单异步保护和真浏览器走查 |
| [.agents/skills/information-architecture/SKILL.md](.agents/skills/information-architecture/SKILL.md) | 按需技能（`--self-contained` / `--skills`）：面向复杂知识库和多视角数据展示，先做外部产品调研与差异性定位，按最易理解原则选择带引注短文、对照表或分层展开视图，保持各视角共用同一对象模型 |
| [.agents/skills/clean-chatgpt-flavor/SKILL.md](.agents/skills/clean-chatgpt-flavor/SKILL.md) | 独立附加技能（独立仓库：[clean-chatgpt-flavor](https://github.com/aaaAlexanderaaa/clean-chatgpt-flavor)）：清理文档与文案里的过度防御免责套话，并在改代码前先盘点无必要的哈希审计、冗余校验和多余防御字段 |
| [.agents/skills/plain-chinese-writing/SKILL.md](.agents/skills/plain-chinese-writing/SKILL.md) | 独立附加技能：用正面写作标准与整段改写方法撰写和润色平实自然的现代中文，不依赖容易诱发反向强化的禁词表 |
