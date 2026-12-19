# nzx-skills

个人日常高频使用的 **3 个 AI Agent Skills**，遵循标准 `SKILL.md` 规范，适用于 Cursor、Claude Code、Codex 与 Antigravity。

---

## 技能说明

### 1. [`mental-modeling`](./skills/mental-modeling/SKILL.md) — 领域思维建模与认知脚手架

融合毛选《实践论》与现代认知科学（图式降维、结构映射、反例推理、ACT-R 产生式编译），用于从零吃透一个陌生复杂领域。拒绝一次性生成万字行业综述，按阶段引导学习者建立直觉模型：

- **四幕对练与审计**：感性素材与本体抽取（提炼 3~5 个不可简化实体） → 四维关系拓扑（向上找根、跨界同构、拮抗对偶、因果回路） → 红队反例证伪（划定失效禁区） → 两难实战沙盒（编译 `IF-THEN` 产生式） → L1~L5 画布成熟度审计。
- **自带脚本与模板**：
  - `scripts/init_domain.py`：在当前目录生成 `./domains/<领域>/CANVAS.md` 与四阶段笔记草稿（支持 `--minimal` 极简一页画布）；
  - `references/`：五阶段详细规约、完整/极简认知画布模板、认知心理学 L5 实战范例。

### 2. [`pure-chat-subagent`](./skills/pure-chat-subagent/SKILL.md) — CLI 空杯纯聊子代理

解决在终端 CLI 默认 Work 模式里盘思路、推敲大纲或改长文时，被两万多 Token 的工具 Schema、仓库规则与软件工程提示词带成 `1-2-3` 汇报腔的问题：

- **核心做法**：不动日常写代码的主配置，在本地剥出零工具、零工程规则、空目录启动的纯聊命令（`agychat`、`codexchat`，可选 `claudechat`）。严格遵循用户主动触发原则：默认不调用，只有用户主动开口要求问空杯时，才由 Work 主代理按指令调起空杯进程（用于推敲立意、盲审挑刺或交叉重写），日常讨论与写作任务绝不自动介入。
- **自带脚本**：`scripts/setup_pure_chat.py`（支持 `--dry-run` 预览、`--install` 自动生成隔离配置与启动脚本、`--verify` 跑单轮 `input_tokens` 对比基准）。
- **转述模式（聊天窗口）**：用户隔着主代理直接和一个空杯来回聊，主代理只原样转话、按空杯要的补材料、守数据边界，不插话；`scripts/relay_chat.py` 维护聊天记录（空杯零历史，每轮重发开场材料和完整记录），发出前扫一遍 IP、密钥、令牌、邮箱、手机号和自定义规则。

### 3. [`deslop-writing`](./skills/deslop-writing/SKILL.md) — 中文非虚构去 AI 味

梳理自 10 篇学术论文与 9 个开源 Humanizer 项目，用于起草、审阅和改写公众号文章、技术文档、需求文档、汇报与邮件：

- **五道工序**：换题检验（删空泛升华） → 读者检验（撤机械加粗与粗体标签列表） → 骨架检验（破除等重三点式） → 段落检验（打断等长豆腐块） → 句子与词检验（清理“不是 X 而是 Y”排比、空洞动词与高频连接词），同时严守事实、数字与限定词不漂移。
- **自带脚本与索引**：`scripts/scan_slop.py`（机械扫描套路线索坐标，支持 `--before` 对账改稿前后的数字与限定词变化）、`references/patterns.md`、`references/sources.md`。

---

## 安装方式

### 方式一：通过 `skills` CLI 安装

```bash
npx skills add nlamps99/nzx-skills
```

### 方式二：克隆仓库并软链（后续 `git pull` 自动同步更新）

```bash
git clone https://github.com/nlamps99/nzx-skills.git ~/code/nzx-skills
cd ~/code/nzx-skills

# 一键软链到本机 Cursor / Claude Code / Codex / Antigravity
python3 scripts/install.py --target all

# 也可只装指定客户端或单个技能
python3 scripts/install.py --target cursor,codex --skill pure-chat-subagent
```

---

## 目录结构

```text
nzx-skills/
├── skills/
│   ├── mental-modeling/         # 领域思维建模与认知脚手架
│   ├── pure-chat-subagent/      # CLI 空杯纯聊子代理
│   └── deslop-writing/          # 中文非虚构去 AI 味
├── scripts/
│   ├── install.py               # 多客户端一键软链/复制安装器
│   └── check_privacy.py         # 隐私路径与密钥自动扫描脚本
└── LICENSE
```

## 相关仓库

- [mental-modeling-skills](https://github.com/nlamps99/mental-modeling-skills)：领域思维建模的六分册独立版仓库
- [product-manager-skills](https://github.com/nlamps99/product-manager-skills)：从 55+ 本经典著作提炼的 33 个产品经理实战技能集

## License

MIT
