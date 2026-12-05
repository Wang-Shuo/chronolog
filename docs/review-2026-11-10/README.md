# ChronoLog 产品与内容评审 2026年11月10日

ChronoLog 已经积累了有价值的官方更新档案，来源引用和内部链接结构也较完整。下一阶段最值得投入的是主题分类、关键节点的可信度、研究入口和检索性能。当前的主要落差是：目标用户希望在几分钟内找到可引用的变化与转折，而产品让他们先面对大量按产品排列的原始记录。

本次建议以 PRODUCT.md 中的行业分析师、投资研究者为主要读者，以“3 分钟内找到一个有来源支持的趋势或转折”为评判任务。所有问题均来自本次线上访问、当前仓库内容和实际校验，没有复用历史审计截图。没有修改产品实现、内容卡片或线上部署。

本报告保留评审当时的证据与结论。后续 P0 本地实现、验证结果和仍未通过的准确率要求，见 [P0 实施与验收记录](../acceptance/p0-semantic-evidence-2026-11-10/README.md)；它们不改写本报告的原始统计或线上截图。

**评审范围与可信边界**

线上版本的部署记录为 `2e43c611fbca11b5a4c867fee8bcde87c3b104ec`，构建时间为 2026-11-07T08:44:45Z；本地 HEAD 为 `e5836b2b1`。两者展示的产品数、发布数和卡片数一致，抽查页面也对应，但未宣称两个提交逐字节相同。全量统计针对当前本地活动记录；界面结论针对实际线上版本。

检查覆盖首页、主题研究、关键节点、产品筛选、代表性产品页、变更卡片、发布页、搜索、月度归档、About、RSS、390px 手机布局。另逐一阅读每个产品最近两张非 digest 卡片的标题、主题与引用摘录，共 90 张，并定向检查语义反例。这是问题诊断样本，不能用来估计全库分类准确率。没有对 21,692 张卡片逐条重新访问官方源，也没有进行真实用户研究、完整读屏测试或标准化网络性能测量。

| 本次核查项目 | 结果 | 对产品的含义 |
| --- | ---: | --- |
| 活动产品 | 45 | 产品目录已经具有足够广度 |
| 活动发布记录 | 6,008 | 具备长期回溯基础 |
| 活动变更卡片 | 21,692 | 需要检索、筛选和编辑精选来控制阅读量 |
| 官方主题 | 29 | 主题本体是核心资产，也会放大分类错误 |
| 有研究摘要的主题 | 7 / 29 | 22 个主题仍显示占位句 |
| 有阶段叙事 Eras 的产品 | 3 / 45 | 只有 ChatGPT、Claude Code、Cursor；10 个产品有定位文字不等于 10 个有阶段分析 |
| 以省略号结尾的标题 | 3,180 / 21,692，14.7% | 标题经常不能独立表达完整变化 |
| 标题含 source link | 166 | 抽取与显示清理不完整 |
| Digest 卡片 | 7,196，33.2% | 卡片数与具体功能变更数不是同一单位 |
| Other changes 卡片 | 2,483，11.4% | 有相当部分已归档材料不能通过主题入口发现 |
| 待主题审核记录 | 2,834 | 应有按读者价值排序的审核队列 |
| 同产品同日同引用的候选组 | 112 | 需要区分同功能重复、不同版本和平台差异，不能直接批量删除 |
| 内部链接校验 | 29,235 个文件，459,518 处链接，0 错误 | 结构完整性较好；该结果不证明语义正确或外部链接仍有效 |
| 线上全文索引资源长度 | 80,500,697 字节，约 80.5 MB | 搜索和侧栏依赖的共享索引过大；实际压缩传输量和耗时未测 |
| 当前 RSS | 30 条，Codex CLI 14 条、Descript 16 条 | 同日其他产品更新被截断在订阅流之外 |

**值得保留的基础**

来源优先的原则很清楚：活动卡片的持久化记录均有非空引用和来源 URL，实际卡片也可以直接打开官方来源。公告时间、采集时间和覆盖起点已有区分，About 也披露了“可访问端点完整”不等于产品全部历史。现有研究摘要能够用日期和来源说明阶段变化，并避免把时间先后写成影响或跟随关系。

视觉上，纸张底色、克制的链接颜色和统一的阅读栏适合研究档案。原生单选框和折叠区提供了良好的基础语义；搜索按 Escape 关闭后，焦点能够回到搜索按钮。手机页面没有整页横向溢出。这些基础应继续保留。

**按影响排序的优化建议**

P0 表示会直接损害研究结论可信度，P1 表示影响核心查找与阅读任务，P2 表示增强长期使用价值；不代表已发生安全事故。

| 优先级 | 问题与当前证据 | 建议 | 验收标准 |
| --- | --- | --- | --- |
| P0 | 主题分类混淆同形词，并污染跨产品关系 | 为 memory、agent、subscription、model 等建立语义边界与反例；分类依据去掉 URL、作者名、HTML 控件和无关上下文 | 本报告中的明确误分全部消除；首次出现与精选节点逐条核验；独立分层样本的主主题准确率目标至少 90% |
| P0 | First in archive 自动采用最早被分类的卡片，未必是可比能力的首次证据 | 把“最早命中该主题的记录”和“审核过的能力节点”分开；只让明确能力证据进入研究比较；未知显示未核实 | 每个可引用的最早节点都有能力定义、公告日期、官方引文和覆盖说明 |
| P1 | 首页按字母排列 45 个产品，首条是 Aider 的无更新提示 | 将研究问题、精选主题与少量近期信号放在首屏；完整更新、产品目录和来源说明分离 | 桌面和手机首屏都可进入主题、产品和搜索；完成一条研究任务不依赖滚动长页 |
| P1 | Agent Mode 比较表有 37 个产品列加时间列，宽 6,922px，容器仅 630px | 默认比较 2–4 个产品；用可搜索的多选器；同时筛选关键节点与时间线；移动端提供纵向分组 | 选定产品在比较表中全部可读；手机不需要横跨几十列；筛选结果可通过 URL 分享 |
| P1 | 选择 ChatGPT 后，年度标题仍显示全部产品的 1,012 条，比较表仍有 38 列 | 明确筛选作用范围；同步更新当前结果数、比较表、年份与空状态 | 选择 ChatGPT 后显示 ChatGPT 当年 3 条的总数，并明确默认仅展开其中 1 条、另 2 条在次级折叠区 |
| P1 | 22 个主题的 Research summary 只有 Explore the dated evidence below；42 个产品没有 Eras | 为高价值主题补充研究问题、3–5 个转折、来源和范围；对尚未策展的页面采用真实的“证据时间线”命名，省去空白叙事段 | 重点主题能回答一个明确问题；没有空的研究摘要或重复占位段 |
| P1 | 标题截断、HTML 碎片、操作提示和 PR 行被当作独立内容 | 将来源解析、事实拆分、展示标题分离；短标题概括变更对象与动作；操作步骤留在功能条目的上下文里 | 标题不存在 source link、summarystrong、孤立 How to find it；精选卡片标题均可独立理解 |
| P1 | 搜索 memory 的前 8 条均为变更卡片，没有主题入口；共享索引约 80.5 MB | 搜索优先展示主题和产品，其次显示带产品、日期和类型的事件；提供产品、时间、主题过滤；导航用小索引，全文搜索按需分片加载 | memory 的主题结果在首屏；侧栏不等待全文索引；有明确加载与错误状态；另在约定设备网络下量化搜索延迟 |
| P1 | About 承诺每条记录均已审核，实际可见的是批次审核机制；公布的采集时间已超出配置阈值 | 区分自动抽取、批次审核、逐条语义复核；首页显示简洁的数据截至时间，产品页区分最近公告与最近核查时间 | 状态文案有可查依据；读者能分清无新公告、采集延迟和审核等待 |
| P1 | 当前 RSS 被两个产品占满；按日期再按路径排序后截取 30 条造成偏置 | 默认 RSS 每次发布合并为一条，或采用经过精选的信号；提供按产品、主题订阅；明确同日排序策略 | 回放当前日期时，不因产品字母顺序漏掉同日其他产品的全部更新 |
| P2 | 研究结果缺少便捷的引用和带范围的导出；内部关系图的信息价值不够直接 | 提供复制引用、筛选结果 CSV/JSON 导出、少量有说明的相关事件；给研究摘要附修订日期与编辑范围 | 读者能带着产品、公告日期、引文和官方 URL 离开页面，不需要手工拼装资料 |
| P2 | 桌面导航过长，手机缺少目录替代；没有 main 地标和明确跳到正文入口 | 添加跳过导航、主内容地标、简明移动导航、可键盘操作的比较区域，保留原生控件与可见焦点 | 从键盘首个焦点可跳到正文；手机可直接进入主题和产品；再进行读屏和放大回流检查 |

**具体内容反例及传播影响**

下列记录不只是措辞问题：它们会改变主题时间线、自动选出的最早节点和相关卡片。建议先按稳定记录 ID 修正，再重建派生内容。

| 记录 | 当前处理 | 应如何理解 |
| --- | --- | --- |
| LM Studio 2026-10-29 maximum-memory controls | Memory and Personalization，并关联到 ChatGPT 2023 年自定义指令 | 运行时内存控制与模型执行配置，不能作为跨会话记忆能力的证据 |
| Open WebUI 2024-09-04 User Agent in ComfyUI | Agent Mode，进入该产品的 First in archive | 引文描述默认 HTTP 请求头与网络访问修复，User-Agent 不等于智能体 |
| Codex CLI 2026-10-29 channel subscription queries | Pricing Model，kind 为 pricing，并出现在首页 | 消息频道订阅查询，不是收费订阅或价格变化 |
| ChatGPT 2026-10-30 Account switching on iOS and Android | Memory and Personalization | 核心变化是账户切换；各账户隔离保存 memory 只是说明 |
| Dify 2026-11-04 summarystrongImprovements… | 一张独立的 Accessibility and Localization 卡片 | 引文只有 HTML summary 标题，不构成一项功能变更 |
| Synthesia 2026-10-21 Moodboards | Music Generation | 文案谈生成视频前选择创意方向，music 是列举内容之一，主主题应围绕视频创作流程 |

相关原始文件：

- [LM Studio 内存控制卡片](</Users/wangshuo/SideProjects/chronolog/Changes/LM Studio/2026-10-29-mac-added-maximum-memory-and-neural-engine-prefill-controls-for-splash-models.md>)
- [Open WebUI User Agent 卡片](</Users/wangshuo/SideProjects/chronolog/Changes/Open WebUI/2024-09-04-user-agent-in-comfyui-added-default-headers-in-comfyui-to-fix-access-issues-impr.md>)
- [Codex CLI 频道订阅卡片](</Users/wangshuo/SideProjects/chronolog/Changes/Codex CLI/2026-10-29-56495-add-paginated-channel-subscription-queries-to-the-local-message-board-feli.md>)
- [Dify HTML 标题卡片](/Users/wangshuo/SideProjects/chronolog/Changes/Dify/2026-11-04-summary-strong-improvements-editing-accessibility-performance-and-operations-str.md)

内容单位也需要重新解释。首页的 21,692 tracked changes 同时包括单条事件和 7,196 张 digest；一张 digest 可能装有数十行原文。它适合表示“归档卡片数”，不适合直接比较产品能力、开发速度或战略投入。产品页可同时展示“发布记录数、事件卡片数、摘要覆盖条目数”，跨产品比较以明确能力事件为单位。

抽样还看到同一发布中的上下文拆散：Cursor Agent SDK 被拆成 “available today” 与 “generally available today”，Descript 的 “How to find it” 被独立标成 Launch，Raycast 的 hotkey Tip 成为独立变更。应当让一张事件卡回答“什么对象发生了什么变化”，把引导步骤、示例、营销说明附回该事件。

LM Studio 0.4.27 发布页的 Summary 仅说明“修复设置提示的显示问题”，下面主要卡片却是 maximum-memory 与 Neural Engine 配置。摘要应概括这次发布的主要变化，不能由第一条来源文本代表整个版本。对零卡片的发布，也应说明是无可提取事实、仅标题、待审核，还是本次只保留官方来源。

**研究层与目录的重排方案**

建议首页依次展示：一句明确用途；可直接点击的研究问题；3–5 个近期精选变化；按任务或产品类型组织的产品目录；数据截至时间和来源说明入口。例如问题入口可以是“哪些产品开始支持持续运行的 Agent”“记忆能力如何从偏好设置走向后台维护”“收费方式有哪些已公告变化”。只有经过来源核查的事实进入精选区。

主题页建议依次展示：研究问题与短结论；纳入比较的产品和时间范围；少量经审核的关键事件；可检索的完整时间线；折叠的覆盖边界。现有主题页开头枚举全部产品名称和每个产品平均卡片数，Agent Mode 的研究摘要要到约 610px 才开始；这些统计可以转到折叠的口径说明。不要用一个长免责声明段落承担所有边界说明，保留简洁范围句，再让覆盖细节按需展开。

当前七个主题摘要主要仍研究 ChatGPT、Claude Code、Cursor。它们的范围说明是诚实的，但与涵盖几十个产品的表格放在一起时，读者容易把摘要当成全体产品的结论。应在摘要上方直接标出“分析覆盖的产品”和“证据更新日期”；新增产品在没有经过编辑核查时保留时间线，不自动纳入趋势结论。

产品目录应统一展示产品类型、所跟踪的具体形态以及别名关系。例如 Windsurf 已在来源说明中标为 Devin Desktop，目录仍仅叫 Windsurf；应显式显示现名与历史名称，并与 Devin 的云端产品区分。PRODUCT.md 中“三产品证据”“十产品范围”等旧状态和当前 45 个产品已经不一致，应从产品目录生成数量信息，单独标出叙事覆盖状态。

**阅读流程核查与截图**

| 步骤 | 任务 | 状态 | 证据 |
| --- | --- | --- | --- |
| 1 | 从首页找到研究主题 | 较差：主题入口被完整更新列表推后 | 图 01 |
| 2 | 阅读主题研究与比较关键节点 | 部分可用：有来源摘要，但信息密度和比较范围过大 | 图 02、03 |
| 3 | 按产品筛选主题时间线 | 部分可用：内容过滤生效，计数与表格范围不联动 | 图 04 |
| 4 | 理解单个产品的演进 | 差异明显：三个产品有叙事，新产品多为空段 | 图 05、06 |
| 5 | 阅读变更及追溯来源 | 引用路径良好，分类与关系可靠性不足 | 图 07 |
| 6 | 用搜索找到记忆能力相关研究 | 可搜索，研究入口和过滤不足 | 图 08 |
| 7 | 从发布页了解一次更新 | 可用，摘要信息量和覆盖解释不足 | 图 09 |
| 8 | 理解数据范围、新鲜度和审核状态 | 信息存在，分布过长，审核措辞需要精确化 | 图 10 |
| 9 | 回看某月更新 | 可用，仍主要是按产品分组的长清单 | 图 11 |
| 10 | 在手机上发现主题并做比较 | 核心任务困难；页面没有整体横向溢出 | 图 12、13 |
| 11 | 通过 RSS 持续获取更新 | 有效 XML，但产品覆盖严重偏斜 | 本目录 live-rss.xml |

**图 01 首页**：1280px 宽度下页面高约 20,548px，Start exploring 位于约 12,121px；顶部先显示没有近期更新的 Aider。左侧目录与右侧目录重复列出大量产品。

![首页的研究入口被长更新列表推后](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/01-home.jpg)

**图 02 主题入口**：研究问题与引文是优点；全部产品和卡片密度统计占据主要首屏，右侧反向链接进一步增加阅读噪声。

![Agent Mode 主题入口](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/02-theme-agent.jpg)

**图 03 关键节点表**：37 个产品加时间列。默认只能看到开头两三个产品，重要节点的可达性取决于横向滚动。

![Agent Mode 的宽比较表](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/03-theme-comparison.jpg)

**图 04 筛选结果**：已选择 ChatGPT，年度标题依然显示全部产品 1,012 entries。该年的 ChatGPT 共 3 条，其中 dots 是默认信号，另两条仍在次级折叠区；关键节点中的 ChatGPT Work 在常规时间线里被折叠，两个视图的重要性规则不一致。

![筛选 ChatGPT 后统计仍保持全量](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/04-theme-filter.jpg)

**图 05 有阶段叙事的产品**：ChatGPT 的 Eras 有明确转折和引用，但产品页先展示十二个月发布频率，最近发布排在较后位置。建议让读者选择“最近变化”和“演进历史”。

![ChatGPT 产品页的频率与阶段叙事](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/05-product-chatgpt.jpg)

**图 06 新产品页**：LM Studio 的 Eras 连续两段说明没有叙事，Recent releases 又有零卡片的版本，难以迅速理解产品及本次更新。

![LM Studio 的空白阶段叙事](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/06-product-new.jpg)

**图 07 卡片与证据**：官方链接可一步到达；但此处内存限制被归入 Memory and Personalization，继续关联到不相干的跨会话记忆记录。

![内存控制卡片的错误主题](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/07-change-card.jpg)

**图 08 搜索**：memory 的八条结果是事件卡片，未呈现 Memory and Personalization 主题。预览可用，但结果列表缺少明显的产品、日期和内容类型。

![memory 搜索结果](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/08-search.jpg)

**图 09 发布页**：Summary 与主卡片不同重点；“2 cards from 8 candidate lines”暴露处理过程，却没有直接解释本版本的主要价值和未整理内容。

![LM Studio 发布页](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/09-release.jpg)

**图 10 来源说明**：采集时间与公告日期有明确区分，这是可信基础。以 2026-11-10 为评审日期，本地记录的 45 个来源元数据均超过各自 max_staleness_days；ChatGPT、Claude Code、Cursor 的最近采集记录在 2026-10-31，其余是 11 月 6–7 日。线上抽查的 About 对应这些日期。这说明已发布档案的新鲜度应被标示，不足以断定后台所有采集任务都停止运行。

![About 中的来源与采集时间](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/10-about.jpg)

**图 11 月度归档**：有前月导航，记录可追溯，但 287 张卡片仍是长清单，且 HTML 标题、泛化标题等问题进入这个入口。

![2026年11月归档](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/11-archive.jpg)

**图 12 手机首页**：390px 宽度下页面高约 31,621px，主题入口在约 17,557px；目录在手机被隐藏，又没有相应导航菜单。

![手机首页](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/12-mobile-home.jpg)

**图 13 手机比较表**：表格宽约 6,835px，容器仅 358px；时间列固定是优点，但默认只见一个完整产品列，主要区域是空单元格。容器没有显式的可聚焦属性或名称，需要补做键盘横向浏览与读屏表头关系测试。

![手机主题比较表](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/13-mobile-theme.jpg)

**建议的实施顺序与验证方法**

1. 先修复研究可信度：处理上述明确误分、HTML 噪声、泛化标题；对最早记录和关键节点实行单独审核；明确批次审核与逐条复核的差别。以来源摘录、主主题、变更类型、是否独立事件作为审核字段。
2. 再完成研究入口：重排首页和主题页，默认比较 2–4 个产品，筛选计数与范围联动；手机提供直接导航。用“比较三个产品的记忆能力演进，并找到一条官方证据”作为贯穿任务。
3. 同期解决规模瓶颈：分离导航索引与全文检索，生成可按需加载的搜索分片；为 RSS 做发布级聚合，提供按产品或主题的静态订阅源。这些改动不需要引入账户或后端。
4. 最后扩大编辑价值：优先补齐 5 个最有研究价值的主题，每个主题提供明确问题、短结论、少量关键证据、适用范围和最近复核时间；然后根据读者需求拓展其他主题。

建议先邀请 5 位目标读者试用，用以下任务做验证：找出一个跨产品变化；找到支持它的官方原文；解释数据覆盖限制；把带产品和时间条件的结果分享给同事。目标是至少 4 人能在 3 分钟内完成主要研究任务。这个指标是下一轮验收建议，不是已经测得的结果。

记录时关注任务完成率、完成时间、误读首次日期的次数、引用复制或来源访问、筛选后继续阅读和回访情况。分类抽检应按产品、主题、来源形态和时间分层，单独报告普通卡片与关键节点准确率。不能用“链接通过率”或“总卡片数”替代这些指标。

**实现定位与复现材料**

| 责任位置 | 需要处理的内容 |
| --- | --- |
| [_scripts/extract.py](/Users/wangshuo/SideProjects/chronolog/_scripts/extract.py:544) | 分类、HTML 与来源结构清理、标题与事件边界 |
| [_scripts/themes.yaml](/Users/wangshuo/SideProjects/chronolog/_scripts/themes.yaml:1) | 主题定义、同形词反例、产品语境 |
| [_scripts/writer.py](/Users/wangshuo/SideProjects/chronolog/_scripts/writer.py:1710) | 首页顺序、主题页首屏、比较范围、筛选计数和发布摘要 |
| [_scripts/editorial.yaml](/Users/wangshuo/SideProjects/chronolog/_scripts/editorial.yaml:1) | 研究摘要、定位、阶段与关键节点 |
| [quartz.layout.ts](/Users/wangshuo/SideProjects/chronolog/quartz.layout.ts:28) | 侧栏目录、手机导航、反向链接密度 |
| [_scripts/feed.tsx](/Users/wangshuo/SideProjects/chronolog/_scripts/feed.tsx:10) | 订阅条目聚合、同日排序及条数截断 |
| [quartz/components/renderPage.tsx](/Users/wangshuo/SideProjects/chronolog/quartz/components/renderPage.tsx:30) | 每页发起共享全文索引请求；持久改动需要经项目 setup 机制保存 |
| [PRODUCT.md](/Users/wangshuo/SideProjects/chronolog/PRODUCT.md:1) | 同步当前目录规模、证据范围和完成状态 |

全量统计与抽样可运行：`.venv/bin/python docs/review-2026-11-10/audit_corpus.py`。它只读取当前内容并更新本目录的评审产物，不改变产品档案。

- [统计结果](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/corpus-audit.json)
- [90 张定向样本](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/latest-samples.json)
- [标题问题样例](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/content-flags.json)
- [重复候选组](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/duplicate-candidates.json)
- [内部链接校验](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/link-validation.json)
- [线上部署信息](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/live-deployment.json)
- [线上 RSS](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/live-rss.xml)
- [线上索引长度](/Users/wangshuo/SideProjects/chronolog/docs/review-2026-11-10/index-size.json)

建议下一轮先交付“可信主题节点与研究入口”这一组改动，用真实研究任务验证后再扩展产品覆盖。
