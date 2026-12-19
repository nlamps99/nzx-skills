---
name: pure-chat-subagent
description: 在 CLI Work 模式中配置并按用户指令调用“零工具、零工程规则、零历史”的空杯纯聊子代理（agychat + codexchat + claudechat，空杯参谋）及转述聊天窗口（relay_chat.py）。默认不调用；仅当用户在当前消息中主动要求本次调用空杯（如明确提出“问一下空杯”“请空杯看看”“开空杯转述窗口”，或显式调用本技能请求咨询空杯）时才加载和执行。用户未主动要求时（包括方案讨论、架构取舍、思路推敲、大纲打磨、长文写作、去 AI 味、抱怨文字干瘪，或仅提及空杯名称、询问用法、修改技能/规则、引用历史结论），严禁加载或调用空杯。
version: 0.6.0
---

# 空杯纯聊子代理（Work + Pure-Chat Hybrid）

在保留 CLI Work 模式完整工程能力（查仓库、跑脚本、改文件、发草稿）的前提下，**仅在用户当次主动要求调用空杯时**，通过命令行把指定材料与问题交给**剥离了工具 Schema、MCP、插件、仓库规则和软件工程系统提示词**的独立纯聊进程（`agychat`、`codexchat` 与 `claudechat`）。

## 调用铁律（仅限用户主动发起）

1. **默认不调用，只有用户主动问才调用**：仅当用户在当前请求中主动要求本次调用空杯（例如明确提出“问一下空杯”“请空杯评一下”“用 agychat / codexchat / claudechat 看看”“开空杯转述窗口”，或显式调用 `/pure-chat-subagent`、`$pure-chat-subagent` 请求咨询空杯）时，才允许加载本技能并运行 `agychat`、`codexchat`、`claudechat`、`relay_chat.py` 或 `setup_pure_chat.py --verify`。
2. **未主动要求时一律不用**：日常方案讨论、架构权衡、提示词或代码评审、征求建议、选题发散、大纲打磨、长文写作、盲审挑刺、去 AI 味（含其他技能如 `deslop-writing` 提到派发独立子代理时），或用户吐槽“文字干瘪、汇报腔重、AI 味浓”，只要用户**没有主动要求用空杯**，一律由当前主代理或宿主内置常规子代理处理，严禁擅自运行任何空杯命令。
3. **仅提及或维护不构成调用指令**：用户在对话中仅提到“空杯”名称、询问空杯配置/用法、要求修改本技能或相关规则、引用过往空杯意见，都不是调用指令；历史对话记忆、其他技能/规则或子代理也不能代替用户当次主动要求。
4. **按要求范围执行，不跨轮自动延续**：只按用户本次指定的任务、进程（若用户指定了具体哪一个/哪几个空杯则只调指定进程；范围不清先向用户确认，不擅自加跑或重试）与轮次执行。前序轮次用过空杯后，后续转向新话题或普通修改且用户未再次主动要求时，直接回到常规模式（已按用户要求开启的 `relay_chat.py` 转述窗口维持至用户说结束关窗）。

## 为什么不用内置 Subagent？

CLI 工具内置的子代理（如 `agy` 的 `self` 或常规 `Task` 子代理）只隔离**对话历史**，仍然默认站在当前代码仓库里启动，完整继承：

1. 软件工程导向的内置系统提示词（如要求 `concise, direct, and to the point`、优先给可执行要点）；
2. 仓库级与全局规则文件（`AGENTS.md`、`CLAUDE.md`、`.cursor/rules`）；
3. 二十多个文件读写、终端执行、桌面/浏览器控制工具与 MCP 的 JSON Schema；
4. 常驻插件与本地 Skills 列表。

实测同一句“回复两个字：正常”（固定 `low` 推理档），默认 Work 模式单轮 `input_tokens` 常在 20,000 以上；切成独立空目录 + 零工具 + 纯对话提示词的空杯进程后，单轮 `input_tokens` 可压到几百以内（codex 0.170 实测：默认 18,076 → `codexchat` 102；agy：默认 9,123 → `agychat` 432；`claudechat` 609），砍掉 95% 以上的背景工程噪音，讨论立意、拆解模糊问题和改写中文长文时不再动辄滑向 `1-2-3` 汇报腔。

---

## 一键安装与验壳

仅在用户主动要求安装、重装或验壳时运行自带脚本（`--verify` 会实际发起空杯模型请求，未获用户主动要求不要自动运行）：

```bash
# 预览将生成的配置（不改本地文件）
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --dry-run

# 安装 ~/.local/bin/agychat、codexchat、claudechat（不触碰日常 ~/.codex 主配置）
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --install

# 可选：给三个空杯各自固定模型（agy 的推理档写在模型 id 里，见 `agy models`）
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --install --force \
  --codex-model gpt-6.2-astra --agy-model gemini-4-carbon-high \
  --claude-model claude-fable-5-2 --claude-effort max

# 跑单轮 input_tokens 对照基准，验证工程外壳是否卸干净
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --verify
```

> 如果本机从仓库目录引用该 Skill，将路径替换为对应目录（如 `.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py`；Claude Code 装在 `~/.claude/skills/pure-chat-subagent/`，见下文“在 Claude Code 里用空杯”）。`--install` 只从用户现有的 `~/.codex/config.toml` 动态继承模型与 Provider 路由并软链 `auth.json`，不会硬编码任何密钥，也不会改动日常写代码用的 `~/.codex/`。新版 codex（实测 0.170）即使关掉所有工具开关，模型目录里的 `tool_mode = code_mode_only` 仍会带出 JavaScript exec/wait 和几个实验工具，还会注入权限、协作模式、环境说明和全局技能清单；脚本会用 `codex debug models` 生成去掉工具的本地模型目录 `~/.codex-chat/model-catalog.json`，并关掉这几段注入。`agychat` 的 agent 设了 `inheritCustomizations: false` 和 `excludeDefaultComponents: true`，不继承全局技能、规则、插件，也不带 agy 默认的说明段落。`claudechat` 用 Claude Code 的打印模式 `claude -p`：`--tools ""` 不给工具，`--system-prompt` 换掉默认系统提示，`--setting-sources ""` 不加载用户、项目和本地设置（钩子、插件、权限），`--strict-mcp-config` 不接 MCP，`--no-session-persistence` 不存会话，在空目录 `~/.claude-empty` 里跑，走本机 Claude Code 自己的登录（订阅）；不能加 `--bare`，它不读钥匙串，订阅登录会报未登录。剩下的几百 token 是 Claude Code 固定附带的身份、运行环境、安全提示和账号信息。用户要求在 codex、agy 或 Claude Code 升级后重装验壳时，重跑 `--install --force`（带上原来的模型参数）并按需运行 `--verify`。

安装完成后确保 `~/.local/bin` 在 `PATH` 中，即可在任意目录直接使用：

- `agychat`：切入 `~/.agy-empty` 空目录并加载零工具 `chat` Agent（底层通常选 Claude Opus / Sonnet）
- `codexchat`：过滤终端注入垫片（如 `cmux-cli-shims`），挂载独立 `~/.codex-chat` 配置并切入空目录运行（底层通常选 GPT 系列）
- `claudechat`：切入 `~/.claude-empty`，用零工具、零设置的 `claude -p` 跑（底层是 Claude，走 Claude Code 订阅）；提示词可作参数，也可从标准输入传入（长数据包用 `claudechat < packet.md`）

---

## 用户主动要求后的四种调度模式

以下模式**仅在用户当次主动要求调用空杯后**启用。人留在 Work 模式主窗口里，按用户指定的模式与进程把纯文本数据包交给空杯（若用户仅指定单一或部分进程，只调被指定的进程）：

### 模式 1：单轮深想与盘大纲（Brainstorm）

可选场景（仅在用户主动要求用空杯推敲时采用）：选题发散、架构权衡、论文/长文立意推敲。

1. **Work 主代理凑齐真材料**：先在仓库里检索源码、实验记录、原书摘录或已有笔记，整理成一份干净的临时输入文件（如 `/tmp/think_packet.txt`），绝不裸丢一句空泛题目。
2. **调空杯进程推敲**：
   ```bash
   ~/.local/bin/agychat --disable-slash-commands -p "$(cat /tmp/think_packet.txt)" > /tmp/ideas_claude.md
   ~/.local/bin/codexchat exec --ephemeral -o /tmp/ideas_gpt.md - < /tmp/think_packet.txt
   ```
3. **Work 主代理收敛落盘**：对比两边思路，结合本地代码/资料定下结构。

### 模式 2：双模型独立盲审（Blind Critique）

可选场景（仅在用户主动要求用空杯盲审时采用）：初稿写完后挑逻辑漏洞、查证据越界、去 AI 味。

1. 把「目标初稿 + 核查标准（如 `deslop-writing` 规范或审稿清单）+ 硬性事实边界」拼进 `/tmp/review_packet.txt`。
2. 并行启动 `agychat` 与 `codexchat` 独立盲审（互不看对方意见）：
   ```bash
   ~/.local/bin/agychat --disable-slash-commands -p "$(cat /tmp/review_packet.txt)" > /tmp/critique_claude.md &
   P1=$!
   ~/.local/bin/codexchat exec --ephemeral -o /tmp/critique_gpt.md - < /tmp/review_packet.txt &
   P2=$!
   wait $P1 $P2
   ```
3. **共识优先 + 本地核查**：两边同时指出的硬伤（如口径混杂、过度推断、套话升华）优先改；涉及本地代码、命令参数或文献原文的疑点，**必须由 Work 主代理回本地文件核实**，不能盲信空杯模型的记忆。

### 模式 3：双模型交叉互改重写（Cross-Polish & Synthesis）

可选场景（仅在用户主动要求用空杯交叉重写时采用）：重要长文、核心文档的终稿打磨。

1. **第一轮（并行独立重写）**：给 `agychat` 和 `codexchat` 同一份「原稿 + 事实账本（不可改歪的数字、路径、格式约束）+ 作者文风参考」，各自产出一版完整改稿 `round1_claude.md` 与 `round1_gpt.md`。
2. **第二轮（交叉互审与融合）**：把两版改稿连同事实账本一起喂回纯聊进程：
   - 让一方挑出两版各自的优缺点、遗漏细节或脚本/参数出入；
   - 取结构与气口最稳的一版做底稿，吸收另一版更准的拆解与过渡句，合成终稿。
3. **第三轮（Work 主代理守门校验）**：
   - 将终稿写回仓库文件；
   - 如安装了 `deslop-writing`，运行 `scan_slop.py <终稿> --before <初稿>` 校验数字、百分比、限定词有无漂移；
   - 涉及前端/公众号排版时，在本地跑渲染预览确认最终视觉效果。

### 模式 4：转述（聊天窗口）

可选场景（仅在用户主动要求直接跟某个空杯来回聊时采用）：用户想自己和某一个空杯来回聊（问清一套东西的结构、一起推敲一个想法），不要主代理在中间理解、核实、总结。主代理只当转话的人和跑腿取材料的人，像维护一个聊天窗口。

主代理只做三件事：

1. **转话**：用户的话一字不改转给空杯；空杯的回复一字不改、整条贴给用户（前面只标一行是哪个空杯），不删、不总结、不加评论。
2. **补材料**：空杯在回复末尾写【要材料】时，按它要的去取（读文件、查代码、跑只读命令），原样补给它，让它接着答，再把它的回答贴给用户；对用户只提一句“它要了什么、已经补给它”。取不到或不能给的，照实告诉空杯给不了、为什么。
3. **守数据边界**：发出去之前照样扫一遍，密钥、服务器地址、个人信息、未脱敏的用户数据不发；命中的遮掉，告诉用户遮了什么。这一条不因为是转述就省掉。

主代理不插话：不核实、不评论、不替用户追问、不改写用户的问题。用户点名问主代理（“你怎么看”“核一下这句”）时才出来说，说完回到窗口。开窗时的开场材料由主代理准备一次：背景、要讨论的东西的原文材料、请空杯扮演的角色，不写主代理自己的结论。一个窗口只对一个空杯；想同时听两家，开两个窗口。

聊天记录由 `scripts/relay_chat.py` 维护：空杯每次都是零历史的新进程，脚本每轮把开场材料和完整记录一起重发，记录存在窗口目录的 `chat.json`。

```bash
S=~/.claude/skills/pure-chat-subagent/scripts/relay_chat.py   # Cursor 等客户端换成对应的安装目录
W="<scratchpad>/kongbei/<主题>-chat"
python3 "$S" open "$W" --cup codexchat [--model <模型 id>] [--effort <推理档>] --brief "$W.brief.md" [--deny deny.txt]
python3 "$S" say  "$W" --file msg.txt          # 用户这一句：先原样写进文件再传，免得 shell 引号改字
python3 "$S" give "$W" path/to/a.py path/to/b.md --note "你要的 X"   # 补材料并让它接着答
python3 "$S" show "$W"                         # 打印聊天记录
```

- `say`、`give` 的标准输出只有空杯这一轮的回复原文；它写了【要材料】的，另在标准错误逐行列出。空杯失败时这一轮不记，可以原样重发。
- 发出去之前脚本先扫新加的内容：像 IP、私钥、令牌、邮箱、手机号的，或 `--deny` 文件里的正则（服务器域名、项目里的账号格式等，一行一条），不发、退出码 3，遮掉后再发；确认是误报（版本号像 IP 之类）才加 `--force`。补材料的文件在空杯那边只显示当前目录下的相对路径，别处的只显示文件名。
- 每轮重发全部记录，聊得越久每轮越贵、越慢；`codexchat` 高推理档每轮可能要几分钟，放后台跑。`agychat` 单条消息约 19 万字节会被静默截断，脚本超过 17 万字节就停下，换 `codexchat` 或 `claudechat` 开新窗口。
- 用户说结束就关窗，记录留在 `chat.json`。之后要不要核实、要不要把结论落盘，回到平常模式由用户定。

---

## 在 Claude Code 里用空杯（Claude 专用）

仅在用户当次主动要求调用空杯的前提下，由 Claude Code 作为 Work 主代理凑材料、调空杯、核实并落盘：

### 安装位置

```bash
python3 ~/code/nzx-skills/scripts/install.py --target claude --skill pure-chat-subagent   # 软链到 ~/.claude/skills/
python3 ~/.claude/skills/pure-chat-subagent/scripts/setup_pure_chat.py --install
python3 ~/.claude/skills/pure-chat-subagent/scripts/setup_pure_chat.py --verify
```

### 为什么不用 Agent 工具的子代理

Agent 工具起的子代理（general-purpose、Explore、Plan 等）只是换了一段新对话：仍在当前仓库启动，带着整套工具说明和面向写代码的系统提示；`fork` 还会继承主对话的全部上下文。当用户主动要求一份“没看过我们讨论”的空杯独立意见时，才用 Bash 调用户指定的 `agychat`、`codexchat` 或 `claudechat`。`claudechat` 底层也是 Claude，和主代理同一个模型家族：它能检验主代理是不是被上下文带偏，但查不出两者共同的盲区，不同视角主要靠另外两个。

### 调用流程

1. **写数据包**：用 Write 写进会话的 scratchpad 目录（系统提示里给出的那个），一件事一个目录，如 `<scratchpad>/kongbei/<主题>/packet.md`。不要写进仓库；没有 scratchpad 时才用 `/tmp`。数据包包含三块：
   - 背景一段，事实与数字（每条注明出处）；
   - 硬约束，以及已经否决的方案和否决理由（免得空杯换个名字再提）；
   - 要它回答的具体问题，以及输出要求（先结论后理由，写出最可能推翻方案的证据和最强的竞争解释）。

   三条底线：
   - **不写主代理自己的结论和倾向。** 要它评审一个方案时，把方案当一份提案给，不说是谁提的、主代理怎么看，否则它容易顺着说。
   - **空杯读不到文件，也上不了网。** 要用的原文、表格、代码片段直接贴进去，不要只给路径或链接。
   - **数据包会原样发给外部模型服务。** 不放密钥、服务器地址、个人信息和未脱敏的用户数据，发出前用 grep 查一遍。

2. **按用户指定调空杯（仅在用户要求多杯并行时并行）**：多杯并行示例（放在同一个 Bash 调用里，设 `run_in_background: true`）：

   ```bash
   P="<scratchpad>/kongbei/<主题>"
   agychat --disable-slash-commands -p "$(cat "$P/packet.md")" > "$P/agy.md" 2> "$P/agy.err" &
   codexchat exec --ephemeral -o "$P/codex.md" - < "$P/packet.md" > "$P/codex.log" 2>&1 &
   claudechat < "$P/packet.md" > "$P/claude.md" 2> "$P/claude.err" &   # 可选的第三个
   wait
   ```

   - Bash 前台调用最长 10 分钟，`codexchat` 用高推理档处理长数据包常要 5–10 分钟，所以放后台跑，等完成通知再读，不要 sleep 轮询。几百字的小问题可以前台跑，`timeout` 设为 `600000`。
   - 等的时候继续做不依赖结果的事（查原文、核数字），并告诉用户正在请空杯看。
   - **agy 单条消息约 19 万字节就会被截断**（模型看到的末尾是 `<truncated N bytes>`），而且命令照样成功返回。数据包超过约 17 万字节时，按段切开，用同一个会话接着发：第一段 `agychat --output-format json -p "...（只回复收到第 1 段）"` 拿到 `conversation_id`，后面每段用 `agychat --conversation <id> --output-format json -p "..."`，最后一段再提问。`codexchat` 和 `claudechat` 走标准输入，没有这个限制。
   - 换模型或推理档：`agychat --model <id>`（档位写在 id 里，如 `gemini-4-carbon-low`，见 `agy models`；包装脚本已固定 `--model` 时不要再加 `--effort`，agy 会判为冲突），`codexchat exec -c model_reasoning_effort='"xhigh"' ...`，`claudechat --model <名字> --effort <档位>`（后传的覆盖包装脚本里的）。主代理是 Claude 时，`agychat` 最好选非 Claude 的模型，这样各方来自不同模型家族。

3. **读结果**：先看退出码和 `agy.err`、`codex.log`、`claude.err`，再用 Read 读完整的输出。还要看回答里有没有提到材料被截断。只成功了一部分，就照实说缺了哪一方的意见，不当成全员独立盲审。

4. **核实再收敛**：两边都提到的点先看；有分歧的，由主代理判断并写出理由。空杯凭记忆说的论文、数字、命令参数，一律回本地文件或用 WebSearch 核实；核不到的不用，也不转述。

5. **汇报分清来源**：写明哪条意见来自哪个空杯（`agychat`、`codexchat`、`claudechat`）、核实后是否成立、主代理同不同意。不整段转贴空杯原文，也不把它们的话说成自己的结论。（转述模式例外：整条原文贴给用户，不加核实和评论，见模式 4。）

6. **多轮（仅在用户主动要求下一轮或交叉互改时进行）**：每次调用都是新进程、零历史。用户要求继续下一轮时，把上一轮的要点、核实后的更正和新问题写进新数据包；交叉互改（模式 3）时把两份输出一起放进去。

### 验壳

仅在用户主动要求验壳时执行（以下验壳命令会实际发起模型请求，日常或升级后不自动跑）：

- 运行 `--verify` 对照基准：`codexchat` 单轮 `input_tokens` 应只有几百；如果到了几千，说明新版本又加了注入，用 `CODEX_HOME=~/.codex-chat codex debug prompt-input "测试"` 看实际发给模型的每一块。
- `claudechat` 用 `printf '回复两个字：正常' | claudechat --output-format json` 看 `usage` 里三项输入相加，应在一千以内。
- `agychat` 用 `agychat --output-format json -p "回复两个字：正常"` 看 `usage.input_tokens`，应在五百以内。到了几千，说明 `chat` agent 还在加载全局技能（如 `~/.agents/skills` 里的整套技能清单）和 agy 自带的文档产物、消息、行为准则、沟通风格等段落：在 `agent.md` 的 frontmatter 里加 `inheritCustomizations: false`（不继承全局技能、规则、插件、子代理和 MCP）和 `excludeDefaultComponents: true`（去掉默认段落和内置工具）。剩下的几百是每轮附带的本地时间、换模型说明和一个后台任务工具 `manage_task`，后者关不掉。

---

## 能力边界（什么时候不要卸壳）

1. **用户未主动要求时绝不调用**：空杯进程默认关闭自动触发；只要用户当前消息没有主动开口要问空杯，任何讨论、评审、写作或润色任务都不得自行调用。
2. **跨文件事实检索与代码修改必须留在 Work 模式**：追源码调用链、核对本地文献库原话、修改多处接口定义时，拿掉读取与搜索工具只会逼模型凭记忆硬猜。
3. **先凑材料再卸壳**：空杯模式解决的是“工程提示词与工具噪音把文风推向汇报腔”，解决不了“没有事实输入”。顺序永远是：**Work 模式搜集真材料 -> 空杯子代理推敲/互改 -> Work 模式核实并落盘**。
4. **推理档位按需控制**：`codexchat` 在 `max` 推理档处理万字长提示词可能耗时 5–10 分钟；日常审稿与重写建议传 `-c model_reasoning_effort='"high"'`，兼顾深度与响应速度。
