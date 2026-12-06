# 来源与证据等级

调研做于 2026-11-12，由 codex CLI 联网读取原文并整理成笔记，之后抽查了笔记里的引用和数字，都能在下载的原文里找到。原文没有存进仓库。下面只列读到了原文的来源。

证据分三等：

- **研究**：有语料或实验，数字可以回到论文核对。
- **自报**：作者说做过测试，语料或方法不公开，无法复现。
- **编辑经验**：来自改稿实践和观察，没有测量。

`SKILL.md` 里的四个成因是把下面的研究拼起来得到的解释。每项研究只支持其中一段，没有哪一项验证了从训练到读者感受的整条链。

## 研究

| 编号 | 出处 | 测到了什么 | 不能拿它说什么 |
|---|---|---|---|
| P1 | Holtzman 等，ICLR 2020，[arXiv:1904.09751](https://arxiv.org/abs/1904.09751) | GPT-2 开放生成的重复率：人类文本 0.28%，贪心解码 73.66%，束搜索 28.94%，核采样 0.36% | 解码方式会影响文本退化；不能说现在的助手都取最高概率的词 |
| P2 | Kobak 等，Science Advances 2025，[10.1126/sciadv.adt3813](https://doi.org/10.1126/sciadv.adt3813) | 约 1510 万篇 PubMed 摘要；2024 年至少 13.5% 的摘要经过 LLM 处理 | 这是语料层面的下界，不能用来判断单篇文章 |
| P3 | Juzek 和 Ward，COLING 2025，[arXiv:2412.11385](https://arxiv.org/abs/2412.11385) | 人类反馈训练是否造成某些词被过度使用，证据不一 | 不能当成定论 |
| P4 | Juzek 和 Ward，2025，[arXiv:2508.01930](https://arxiv.org/abs/2508.01930) | Llama 指令模型比基础模型多用的 814 个词里，813 个也比人类基线用得多；偏好实验里参与者选高分措辞的比例是 52.4% 对 47.6% | 一个小模型、医学摘要续写，偏好差距很小 |
| P5 | Reinhart 等，PNAS 2025，[10.1073/pnas.2422455122](https://doi.org/10.1073/pnas.2422455122) | GPT-4o 的现在分词从句是人类的 5.3 倍，名词化 2.1 倍；模型随体裁调整写法的幅度比人小 | 英文结果，不能直接套到中文句法上 |
| P6 | Sharma 等，[arXiv:2310.13548](https://arxiv.org/abs/2310.13548) | 偏好模型有时为了迎合用户而牺牲真实性 | 研究的是观点迎合，不是文风；“面面俱到、正向收尾”是由此做的推断。会议发表信息没有核实 |
| P7 | Doshi 和 Hauser，Science Advances 2024，[10.1126/sciadv.adn5290](https://doi.org/10.1126/sciadv.adn5290) | 得到 AI 点子的作者，单篇故事评分更高，故事之间更相似 | 任务是八句话的英文短故事 |
| P8 | Russell 等，ACL 2025，[10.18653/v1/2025.acl-long.267](https://doi.org/10.18653/v1/2025.acl-long.267) | 五名常用 ChatGPT 的标注者按多数票判断 300 篇文章只错 1 篇；理由里词汇占 53.1%、句子结构 35.9%、原创性 23.7%（一条理由可属多类） | 英文文章；说明熟练读者认得出，不说明普通读者也能 |
| P9 | 朱君辉等，CCL 2023，[2023.ccl-1.46](https://aclanthology.org/2023.ccl-1.46/) | 中文问答语料里，ChatGPT 的回答更长、分段更多、句长变化更小、并列短语更多、语体偏书面 | 只测了问答体裁和当时的模型 |
| P10 | Li 和 Zhang，CCL 2025，[2025.ccl-1.64](https://aclanthology.org/2025.ccl-1.64/) | 微博评论里，AI 评论更长、标点更规整、情感词更多 | 只说明平台语体会影响判断，不说明所有中文都该少用规范标点或情感词 |

## 现成的 skill 和提示词

都属于编辑经验，另有注明的除外。

| 来源 | 采纳了什么 | 没有采纳什么 |
|---|---|---|
| [adewale/anti-slop-writing](https://github.com/adewale/anti-slop-writing) | 压平检验和关系检验；对比句分三种情况；缺事实时问作者；对自己的改写再查一遍。它的开发复盘记录了改写器为求具体而编造工具名和数字 | 英文禁用词表；固定的改写示范句；打分 |
| [LifelongLazyLearner/qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei) | 先记下不能丢的信息再改；仲裁顺序；排除不等于肯定；不为人味加错字、第一人称和经历；模式目录的分层和保护条件 | 门检和固定输出格式；按平台、品牌、白名单拆开的多份参考文件 |
| [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh) | 模式清单是线索不是黑名单；每条模式配保留条件；原文没有细节时可以保持概括；文件里只改散文正文 | 31 条逐条的改写前后对照 |
| [blader/humanizer](https://github.com/blader/humanizer) | 每句都要给读者新东西；词汇习惯随模型版本变，结构习惯更持久 | 英文模式细目 |
| [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) | 各层级的重复总结；专业术语不等于坏行话 | — |
| [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | 作为反例：强规则会误伤 | 清副词、禁被动、禁破折号。它的示例在改写时删掉了范围限定，规则禁破折号而示例里用了 |
| [VincentOld/stop-slop-zh](https://github.com/VincentOld/stop-slop-zh) | 改写要拆骨架，换词不算 | 示例里凭空添加数字和故事 |
| [hylarucoder/ai-flavor-remover](https://github.com/hylarucoder/ai-flavor-remover) | — | 加感官细节、情感、第一人称；自报检测率从约 70% 降到约 17%，无法复现 |
| [larashero3-dotcom/lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（自报） | 提醒：破折号偏好在不同模型上方向相反，数字密度差异接近零，所以不按标点和数字密度设硬指标 | 具体数值，语料不公开 |

## 维基百科的观察页

- 英文 [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)：清单是描述，不是规定；只擦掉表面症状会让更深的问题更难发现。
- 中文 [Wikipedia:AI生成文的特徵](https://zh.wikipedia.org/wiki/Wikipedia:AI生成文的特徵)：有中文案例，同样声明是描述不是规定。
- Jill Walker Rettberg 的[文体错位假说](https://jilltxt.net/genre-glitches-and-unexpected-promotional-phrases-as-a-sign-of-ai-writing/)：宣传腔出现在不该出现的体裁里。文中被怀疑的记者后来确认没有用 AI，这也是“症状不能判断作者”的一个例子。

## 没能核实的

- Sam Kriss 在《纽约时报》的文章和 meresophistry 的 Substack 文章：请求超时，没读到。
- 朱宥勋谈“AI 腔”的文章：只见到维基页面的转引。
- [tropes.fyi](https://tropes.fyi/)：只读了首页。
- `paper-deep-reading` 4.9 节引用的 CHI 2024（10.1145/3613904.3642731）和 EMNLP 2025（10.18653/v1/2025.emnlp-main.1163）两篇：这次没有读。
- 搜索引擎查询全部超时，来源是靠 GitHub、arXiv、ACL Anthology、PMC 和维基页面直接读到的，所以中文社区的文章覆盖得少。

## 没有采纳的做法

| 做法 | 不采纳的原因 |
|---|---|
| 禁用词表、一律禁某种句式或标点 | 误伤正常表达；词表随模型版本过时；换词以后骨架还在 |
| 加个人经历、情绪、口头语来增加人味 | 等于编造；也和本仓库文章“作者不出场”“分析型口吻”的约定冲突 |
| 以检测器得分为目标 | 检测率和读者感受是两回事；自报数字无法复现 |
| 给每条模式配一句“正确写法” | 示范句会被原样套进正文。`paper-deep-reading` 4.9 节和 `wechat-publisher/WRITING.md` 都记过这个教训 |
| 规定句长方差、加粗数量、破折号上限等数值指标 | 统计差异是群体层面的，拿来当单篇的改稿目标会导致硬拆句子 |
