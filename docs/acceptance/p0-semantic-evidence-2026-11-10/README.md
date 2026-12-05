# P0 实施与验收记录 · 2026-11-10

本轮已完成本地的语义边界修复、证据审核机制和自动候选隔离；**P0 仍不能宣称全部验收通过**。冻结规则后的独立分层样本仅有 28/90（31.1%）与严格主主题审核标签一致，未达到原评审的 90% 目标。目前最好旧开发结果为 **74/90（82.2%）**，最好分组开发验证为 **96/133（72.2%）**，仍不能替代独立验收。所有修改均在本地，未提交、推送或部署。

本轮于 **2026-11-11 按用户要求结束模型实验并收尾清理**。已删除本次下载及派生的 8 个模型、专用实验环境和缓存、临时实验代码、13 份刷新中间目录和 5 份重复站点构建；保留正式产品与压缩后的实验、输入和审阅证据。清理后可用空间增加约 **73.0 GiB（78.4 GB）**，达到约 **83.4 GiB**。详见 [收尾与清理记录](cleanup-2026-11-11/README.md)。这次收尾不改变独立 90% 验收未通过的结论。

最新完成一轮训练标签源文诊断：88 条冻结判断中有 12 条与旧标签存在明确分歧，另有 9 条需要进一步裁定；这不是独立标签真值或全库错误率。10 条分歧也影响当前产品的有效审核登记，已据原始证据修正并完成 r12 离线刷新（155 个文件变化）；r13 重复刷新为 no-change。**786 项全量测试通过**，所有原始来源、路径和采集时间保留。最后的完整训练审阅停在 **252/561**，尚余 309 条，已有 34 条需要进一步裁定；没有重训模型、改写旧实验标签或选择新独立样本。[最终检查点](cleanup-2026-11-11/final-training-audit-status.json) 已单独保存；文末 220 条的 r13 历史检查点保持原样。

上一阶段完成 v3 的只读应用回放与双门槛评分工具，74 项定向、786 项全量测试通过。既有 133 条及 90 条开发输出通过新 helper 回放，旧 90 条评分与原评分器逐项一致。工作区状态输出意外暴露的文件名已保守补入排除登记；当前合格普通记录为 12,676 条，180 条配额不变且仍可满足。最新使用 [重新核对的 v3 协议](evaluation-tooling-v3/protocol-current.json)、[配额](evaluation-tooling-v3/allocation-current.json) 和 [合并排除清单](evaluation-tooling-v3/current-exclusion-ids.json)；旧 v3 检查点保留不变，不能再当作当前排除登记的核验。评分工具阶段的源码／产品一致性检查是历史检查点，随后审核登记和产品档案已有下述 r12 修正。

独立验收准备审计发现：**原 v2 的 180 条分层配额不可满足**。DeepSeek API 与 Granola 的近期层各只剩 1 条合格记录，协议要求每层 2 条；其他 88 层数量足够，按原配额最多只能取 178 条。后续重新检查两个官方端点，47 次发布及其解析正文都与历史抓取一致，没有新增材料。当前已预先制定 [v3 协议](evaluation-protocol-v3.json)：保留原始总体、180 条样本、45 个产品、90 个产品/时期分层与 90% 目标；两个缺额分配给其他层，并同时要求原始准确率和产品/时期等权准确率达到 90%。[配额与计分复核](independent-evaluation-design-v3/verification.json) 已通过。分类器尚未冻结，没有计算记录抽样排序、选择或展示新的验收样本；v2 文件与原冻结失败结果保留不变。

后续完成一次低维类别分数修正的可行性诊断：只用已保存的 9B logits，为每个类别学习一个固定偏移。训练内部按发布组交叉验证从 337/561 提升至 347/561，但原 133 条开发验证仍为 **79/133**，纠正 1 条、回退 1 条，没有通过预先固定的 84 条门槛，因此不扩展 27B 或旧 90 条。本次没有新的模型推理或独立准确率结论；见 [诊断结论](offset-calibration-evidence-v1/results/conclusion.json)。

最新候选比较实验已完整结束并通过生产回放，但只有 **93/133（69.9%）** 正确，低于当前最好 96/133。它纠正了原方案的 9 条错误，也引入了 12 条回退。预先固定的五种组合权重结果为 **96、96、94、94、93**；按平局取较小新权重的规则，仍选原方案。没有扩展这次实验的旧 90 条、安装候选或选择新独立 180 条；候选覆盖上限 127/133 也没有被当作分类准确率。见 [本次结论](larger-model-evidence/shortlist-classifier-v1/shortlist-classifier-v1/conclusion.json) 和 [组合结论](larger-model-evidence/shortlist-ensemble-v1/shortlist-ensemble-v1/conclusion.json)。

后续语义案例分类实验也已完整结束并通过生产回放，结果为 **86/133（64.7%）**，纠正原方案 7 条、回退 17 条。预先冻结的五种组合结果为 **96、95、90、86、86**，仍保留原方案，没有扩展旧 90 条或安装候选。见 [完整结论](larger-model-evidence/dense-example-classifier-v1/dense-example-classifier-v1/conclusion.json) 和 [组合结论](larger-model-evidence/dense-example-ensemble-v1/dense-example-ensemble-v1/conclusion.json)。此前 [试跑检查点](larger-model-evidence/dense-example-preflight-v1/dense-example-classifier-v1/preflight/checkpoint.json) 保留原样。

另完成一次检索输入对照：只用完整标题与引文计算相似度，原四字段仍完整保留给分类器。前三近邻的同主题覆盖从 75/133 降至 69/133，没有通过事先冻结的新分类试验门槛，故没有再运行这条路径的 27B 分类。当前没有新的准确率改善或未结束的本轮推理任务。

## 已实现的行为

- 分类输入去掉链接目标、作者署名、HTML 控件和部分代码路径，保留链接文字、真实产品命令与原始引文。区分持久记忆与运行内存、智能体与 HTTP User-Agent、付费订阅与消息订阅、AI 模型与数据/业务模型，以及音乐生成与视频素材、播放控制。
- 原评审的六个明确反例全部修正。HTML 标题记录保留原文件与证据，标为 superseded 后退出活动档案；其余记录沿用原 ID、日期、URL 和路径。派生主题、相邻记录、产品页和归档已重建。
- 新增 442 条逐条审核决定，包含原始证据指纹、目标主题、理由、审核者和日期。当前有 419 张活动卡片通过这一级主题审核。审核者为 Codex；这不是人工签字，也不代表重新访问了上游网页。
- 主题页优先展示审核过的分类，自动匹配进入折叠的 **Unreviewed archive candidates**。普通卡片显示分类是否经过审核；审核证据变化或决定被移除后，审核状态失效。完整来源档案仍可查阅。
- 原有 27 个精选候选逐条核对归档原文后保留 25 个能力节点（Agent Mode 13、Pricing Model 12），另 2 个因没有具体能力变化而退出精选。每个节点有能力描述、公告日、官方摘录、URL、覆盖限制、审核者和日期。
- **Earliest reviewed evidence** 只取已审核节点；缺失显示 **Not verified**，无审核主题显示明确空状态。最早分类命中记录单独折叠，卡片关系也明确为未经审核的档案顺序。没有自动补齐精选或“首次能力”结论。
- `--refresh` 支持离线重建；不会采集网络来源、刷新采集时间或制造新的来源沉默观察。
- 自动生成的 digest 标题与描述会随主题修正同步更新；r6 修复了 75 条残留旧主题的文案，自定义文字、原始证据和路径保持不变。
- 可选的离线模型候选包已接入采集和刷新共用路径：完整预测绑定输入、模型、提示和分类契约；有效审核决定优先，过期输入阻止事务，非事件沿用保留原文件的退休机制。候选不能授予审核或能力节点资格。当前没有安装 `_scripts/semantic_candidates.json`，主档案仍未启用模型分类。

## 验证结果

| 核查 | 结果 |
| --- | --- |
| 全量测试 | r12 产品修正及本次清理后均为 786 项通过；见 training-label-audit-v2/tests-r12.log 与 cleanup-2026-11-11/tests-after-cleanup.log。更早测试记录保留 |
| 原始证据完整性 | 21,692 条原始记录的来源指纹、原始引文、日期、来源身份和 slug 保持一致 |
| 文件路径 | 原来已跟踪的变更文件全部保留；仅改变活动/归档状态 |
| 来源覆盖与采集时间 | 离线重建前后完全一致 |
| 当前档案 | 6,008 个活动发布，21,587 张活动卡片；原始记录中 105 张非事件已归档为 superseded |
| 主题审核 | 419 张活动卡片；其余自动分类仍是候选 |
| 能力比较 | 25 个节点验证通过，来源、发布、日期、主题和证据指纹一致 |
| 链接与机器区域 | 全库链接校验、机器区域完整性检查通过；r6 检查 29,235 个文件、456,743 处内部链接，0 错误 |
| Quartz 与发布集合 | r13 构建成功；HTML、搜索索引、RSS、sitemap 的活动记录集合校验通过；27,921 个 HTML 页面、938,113 处 HTML 内部链接检查通过；见 training-label-audit-v2/build-r13-verification.json 及 publication-r13.json。清理仅删除可再生成构建，未修改正式档案或生产源码 |
| 实际 HTML 与浏览器 | r13 的 29 个主题页审核边界、75 条摘要文案及十条最新审核修正的实际 HTML 核查通过。最近的桌面浏览器检查仍为 r7 的 Dify、Memory 和 Agent；本次清理没有新增浏览器检查 |
| 实际重复执行 | r13 默认路径全库刷新为 no-change，0 个文件变化；6,008 个发布、21,587 张卡片和 419 张活动审核卡片保持一致；没有安装候选包。清理后保留刷新清单，重复 staging 目录已删除 |

r1 更新 4,719 个文件；后续 r2 更新 19,602 个文件，包含分类状态文案和派生页面变化。这些数量不是新增产品功能数。

## 语义抽样与未通过项

冻结样本采用固定种子，从每个产品的早期、近期普通卡片中各选一张，共 45 个产品、90 张；排除之前用于诊断的样本和原评审中查看的近期卡片。代码指纹及预测结果先保存，审阅视图只显示产品、标题与原文。标签按单一主主题判断，孤立操作说明、HTML 媒体和裸标题计为非事件。

预测与本次标签一致 **28/90（31.1%）**。这是等产品分层样本的检查结果，不能解释为按卡片数加权的全库准确率，也不是独立人工验证。复杂事件的主主题有判断空间，但结果足以说明：仅增加关键词和定向规则不足以支持 90% 的质量承诺。

抽样揭示的已知错误已转为绑定来源的编辑决定。修正后的样本通过属于回归验证，**不计作新的独立准确率**。此前 320 张校准/诊断样本的结果也不作为盲测。普通档案的研究可信度通过审核隔离保证；要宣称自动主主题质量达到目标，仍需更可靠的语义分类方案、独立标签复核和新的冻结评估。

当前没有重新采集全库来源，没有验证所有外部链接的实时可用性，没有完成全库逐条人工复核；后续两个端点的只读核查另见下文。P1 的首页重排、宽表、搜索索引和 RSS 排序不在本轮范围。

## 原评审 P0 要求与当前证据

| 原要求 | 当前状态 | 证据与剩余条件 |
| --- | --- | --- |
| 消除六个明确误分，阻止来源噪声参与分类 | 本地实现完成 | 六例修正、原始证据和路径保留；最新 [786 项测试](training-label-audit-v2/tests-r12.log) 覆盖既有语义边界、HTML、候选应用和评分约束。新发现的十项审核主题已修正，见 [修正登记](training-label-audit-v2/production-corrections.json) |
| 自动主主题在独立分层样本上至少达到 90% | **未通过** | 原冻结结果 28/90 保持不变；74/90 和 96/133 均为开发结果，不能充当独立验收 |
| 新独立样本不复用已审阅、训练或回归材料 | 排除登记及 v3 配额重新核对完成；尚未抽样 | [当前合并排除清单](evaluation-tooling-v3/current-exclusion-ids.json) 承接 [203 个来源的原审计](independent-evaluation-readiness-v1/source-manifest.json)，累计排除 2,138 条；[重新核对的 180 条配额](evaluation-tooling-v3/allocation-current.json) 数量足够，最终分类器及应用配置尚未冻结 |
| 每个可引用最早节点都有能力定义、日期、官方引文和覆盖说明 | 现有 25 个能力节点的本地验证完成 | Agent Mode 13 个、Pricing Model 12 个；审核基于归档原文，由 Codex 执行，不是重新访问全部官方网页或独立人工签字 |
| 最早分类命中与审核能力节点分开，未知显示未核实 | 本地实现及输出验证完成 | Earliest reviewed evidence 仅使用审核节点，其余显示 Not verified；最新 [r13 主题 HTML 核查](training-label-audit-v2/rendered-r13-verification.json) 覆盖全部 29 个主题。最近浏览器验证仍是 r7，本轮没有新增浏览器验证 |
| 修复不会损失原始档案，未来刷新不会绕过审核边界 | 本地验证完成 | 原始来源指纹、保留路径、离线刷新幂等、候选回放均有记录；没有安装模型候选包。绿色测试证明实现约束，不证明自动分类达到 90% |

后续独立验收仍需冻结足够可靠的分类方法和最终应用路径。两个稀疏层的配额变更已在任何新抽样或标签审阅之前以 v3 明确记录，原始总体和样本总数保持不变；不能通过复用已见记录、移除退休案例或重复抽取样本来消除约束。v3 同时保留原始 180 条正确率门槛和 v2 的产品/时期等权估计口径，不以样本配额不均衡放宽质量要求。

## 独立验收资格审计 v1

本节保留 v1 检查点的统计。后续官方来源核对时补登记 5 条检索中暴露标题的旧记录，当前合并排除为 1,566 条、合格普通记录为 13,106 条；两个稀疏层的合格数量没有变化。当前配额设计与只读复核命令见下文 v3 节。

原评审的最近 90 条样本以文件路径保存，直接扫描 `card_id` 会漏掉其中 77 条。此次按实际档案文件读取稳定 ID，也核对了原评审的标题问题与重复候选子集、回归测试中的显式 ID 和完整引文，以及 157 个模型输入清单。模型清单仅取训练、验证、开发与剔除记录的输入字段，没有把原始全量总体或全库来源指纹当成已见样本。36 条合成教学材料不属于档案总体。

在保留原 695 条补充登记的基础上，新增登记 436 条既有材料，现为 1,131 条；这不是新增训练样本或新一轮标注。与其他协议来源合并后，共排除 1,561 条档案记录，其中普通卡片 1,385 条、digest 176 条。早期与近期仍按原始普通总体先排序、对半分层，再排除已见记录；后续退休的记录继续留在原始总体与可能的评估分母。

| 数量不足的层 | 原始普通记录 | 排除后合格记录 | 协议要求 |
| --- | ---: | ---: | ---: |
| DeepSeek API · 近期 | 10 | 1 | 2 |
| Granola · 近期 | 9 | 1 | 2 |

独立复算核对了 90 个分层计数、203 个来源文件指纹、全部旧登记的保留，以及合并清单与来源集合的一致性。审计只输出分层数量和已知排除 ID，不输出未见记录的 ID、内容或任何抽样排序。它验证的是持久化材料的登记覆盖，不能排除未登记的人工浏览或改写引文暴露；原协议按卡片 ID 排除，也不保证发布组与语义近重复之间完全独立。

- [历史审计程序](audit_holdout_readiness_v1.py)，其 `--check` 绑定 v1 当时的排除登记；后续登记变更后，当前状态应使用下文 v3 的复核命令，不覆盖这个历史检查点
- [原补充清单备份](independent-evaluation-readiness-v1/development-exclusions-before.json)、[本次新增登记及来源](independent-evaluation-readiness-v1/registry-additions.json)
- [资格数量、总体及排除指纹](independent-evaluation-readiness-v1/report.json)、[完整排除 ID](independent-evaluation-readiness-v1/exclusion-ids.json)、[来源清单](independent-evaluation-readiness-v1/source-manifest.json)、[复算结果](independent-evaluation-readiness-v1/verification.json)

本轮仅补充验收材料与开发排除登记，没有修改生产代码、产品档案、分类标签或部署；因此没有重复运行未改变的全量生产测试或构建。

## 可复核材料

- [原始六例及实际结果](archive-verification.json)
- [全部源记录指纹基线](before-source-fingerprints.json.gz)
- [冻结样本、预测与代码指纹](confirmatory-sample.json)、[预先保存的审核标签](confirmatory-labels.json)、[冻结评估结果](confirmatory-result.json)
- [早期诊断样本](semantic-review-samples.json)、[后续定向诊断](semantic-diagnostic-extensions.json)
- [测试日志](tests.log)、[档案完整性日志](archive-verification.log)、[构建日志](build.log)、[发布集合核查](publication.json)
- [实际 HTML 核查](rendered-verification.json)、[浏览器核查](browser-verification.json)
- [r2 重建清单](refresh-r2-manifest.json)、[r3 幂等清单](refresh-r3-manifest.json)
- [重复执行的核查脚本](verify_archive.py)
- [候选应用路径全量测试](tests-candidate-application-v2.log)、[新增代码后的默认路径全库重跑](refresh-r10-manifest.json)

审核来源在 `_scripts/semantic_reviews.yaml` 和 `_scripts/capability_reviews.yaml`，使用方式见仓库 README 的 Offline semantic refresh。

## 后续分类机制诊断

复查区分了历史保守修复与全量重判：在同一批已知的 90 张样本上，不加载来源绑定的审核答案，原分类为 27/90，当前保守修复为 29/90，按完整引文重判为 28/90，按标题与完整引文重判为 30/90。当前输入清理新增了通用媒体控件处理，故这里的结果与原冻结运行略有差异。详见 [规则路径对比](rule-reclassification-diagnostic-v2.json)。这些都是开发诊断，原独立冻结结果 28/90 保持不变。

所有 29 个主题及 holding 类别已补充统一定义与边界。新增的 `semantic_model.py`、`run_semantic_classification.py` 和 `score_semantic_classification.py` 用于可复核的本机语义模型试验：输入不包含旧分类或审核答案；完整证据不得截断；模型、提示词、源码和输入均冻结；无效或缺失结果计为错误；模型结果仅具有自动候选状态，不能授予审核资格。

模型试验尚未安装为主档案候选，也没有产生新的独立准确率结论。可选的离线候选应用路径已经实现并通过测试；打包完整性不代表分类质量验收通过。后续独立验证必须全部覆盖 180 条输入，且 reviewed_overrides 为 0，不能把审核答案、规则回退或缺失预测计为模型成功。Qwen3.5-9B 4-bit 的完整开发运行如下；全部使用此前已知的 90 张案例，不能用于独立验收。

| 方案 | 严格主主题一致数 |
| --- | ---: |
| 主题定义，五条记录共享上下文 | 54/90（60.0%） |
| 明确事件边界，先描述变化再选主题 | 59/90（65.6%） |
| 合成教学例子，每请求一条记录 | 65/90（72.2%） |
| 单条请求，从固定词表的单 token 类别代码中取最大 logit | 69/90（76.7%） |
| 固定词表 + BM25 检索的 5 个其他已审核案例 | 60/90（66.7%） |
| 固定模型隐状态 + 线性分类修正 | 63/90（70.0%） |
| 固定模型类别分数 + BGE 语义向量分类修正 | 65/90（72.2%） |
| 扩充训练数据 + 最后一层 MLP 的 LoRA，完整模型推理复验 | 58/90（64.4%） |
| 扩充训练数据 + 最后注意力层的 query/output 与 MLP LoRA，完整模型推理复验 | 67/90（74.4%） |

固定词表消除了模型生成非法主题名的问题，但仍有 21 条主主题错误，尚不足以用于全库自动回填。词表内条件概率不是经过校准的置信度。缓存核查未发现提示缓存被记录之间相互污染；多条记录共享上下文会改变标签，因此运行器默认改为每请求一条。

另保留三次不完整试验：混批合成例子运行在生成非法主题后停止；两次启用推理的试跑（贪心解码、官方推荐采样参数）均在首批耗尽 4,800 token 输出预算，未得到有效 JSON。这些不完整运行不作为完整准确率结论。

媒体清理已落实到 r4/r5：新增退休两条纯播放器/图片控件记录；同时修正字面量 HTML 元素名被误当成播放器的问题，对 Dify 的 HTML 媒体渲染记录补充来源绑定的 Interface Experience 审核。r4 完整源记录核查通过；r5 的全部活动源指纹与已验证的 r4 相同，442 项审核决定全部应用，456,743 处内部链接检查无错误。原 r3 构建与浏览器材料继续保留，后续改动以独立保存的 r7 验证材料为准。

r6 同步 75 条生成式 digest 文案，共改变 90 个派生文件；活动来源指纹与 r5 相同，残留旧主题模板文案为 0。r7 完整离线重跑确认为 no-change；当前快照的构建、发布集合、实际 HTML 与桌面浏览器复验均已完成。补充验证完成于 2026-11-11（Asia/Shanghai），使用 11 月 10 日的离线内容快照，没有更新来源采集时间。

扩展的 HTML 核查最初沿用了默认 Quartz 标题 class、原始 digest 描述以及唯一 H1 的假设，与本项目模板不符；核查脚本已按实际页面主标题、文档标题、持久化描述和搜索摘要校正后通过，失败日志仍保留。此次没有因这些断言修改产品源码或原始引文。浏览器中额外看到的卡片标题与分类已加入 v2 排除清单，新的独立样本仍未选择。

后续有限推理试验把每条记录的推理预算限制为 256 token，再约束到一个主题代码。固定前 10 条试跑只有 3 条与标签一致，9 条需要模型计算的记录全部触及预算，因此停止扩展。它是失败的开发试跑；按完整分母记录为 3/90、complete=false，不能把 3/10 当成新的总体准确率，也未用于全库分类。

案例检索试验使用 351 条来源指纹有效的其他审核记录，排除这 90 条记录及规范化后完全相同的引文，以 BM25 为每次请求选择最多 5 个例子。完整运行得到 60/90，低于不检索案例的 69/90。候选提示、案例集合、每条记录使用的例子、模型信息和全部预测均已保存。两项新增试验均未达到改进目的，不接入生产流程。该阶段最好开发结果为 76.7%，原独立冻结失败结果为 31.1%；剩余工作需要更可靠的分类方案，再冻结生产应用路径并执行 v2 验证，不能把已实现的审核隔离当作数值目标通过。

监督适配试验继续使用 351 条其他审核记录与 36 条合成例子。按来源发布分组，324 条训练、63 条验证；同一发布不跨组，合成例子只进训练。冻结 Qwen3.5-9B 的权重，提取答案位置隐状态与 31 类 logits；提取后原生预测与此前 69/90 方案逐条一致。线性修正只按分组验证结果选择正则化参数，未读取这 90 条开发样本的答案；最终开发结果为 63/90。

后续增加本机 BGE-base-en-v1.5 语义向量，对完整输入按 480 token 分段并加权合并，没有截断证据；仍只用同一分组验证选择语义特征或组合特征与正则化参数。最终选择语义特征，开发结果为 65/90，仍低于原生方案。MPS 运行因系统算子错误中止，失败日志保留；CPU 重跑完整处理 477 条输入、478 个分段。两种适配器均不进入生产；模型、编码器、权重、脚本、输入和日志的指纹及可归档副本见 [监督适配证据清单](classifier-adaptation-evidence.json)。这些结果不能替代独立验证，也没有改变原有审核标签。

下一轮先扩充训练数据：按预先保存的种子与原始总体中的产品、早期/近期分层选择 351 条记录，覆盖 45 个产品；每层最多四条，保留至少两条可用于未来独立验证的记录。选择时排除旧开发样本所属发布和其他已查看记录，查看内容前将全部新增 ID 写入 v2 排除清单。标注视图仅展示产品、日期、标题、完整归档引文和来源发布标题，隐藏旧主题与模型预测；351 条均已写入单标签及理由。它们是 Codex 辅助的训练标注，没有授予产品卡片审核状态，也不是独立人工签字。

合并后原有 738 条训练材料中，四条涉及相同引文的标签冲突、三条为重复引文、一条与旧开发输入的完整引文相同，均在拟合前剔除。保留 730 条，按来源发布分组为 597 条训练、133 条验证，合成例子仍只进入训练。标签冲突原件保留，不依据后续模型结果改写答案。该批数据平衡了产品和时期，但没有保证每个主题均衡；少数主题仍只有很少例子。新独立 180 条尚未选择。见 [训练扩充证据](training-expansion-evidence/manifest.json)。

使用这批数据训练了实际模型最后一层 MLP 的 LoRA，冻结全部注意力与之前的层。按预先定义的 4 组秩/学习率和 4 个轮数检查点，在 133 条分组验证中选择秩 16、学习率 0.0001、8 轮；验证为 88/133（原生模型 79/133）。全 730 条重训后的旧开发结果只有 **58/90（64.4%）**，低于原生模型。通过完整 Qwen 模型重新运行后，验证 133 条、开发 90 条的分类均与缓存特征路径逐条一致，排除了这两条路径差异导致回退的解释。该适配器不进入生产。

特征提取最初要求单 token 与批量量化矩阵运算逐浮点值完全相等，因此断言失败；失败脚本和日志保留。后续记录数值舍入差异，全部 820 条原生类别一致，旧 90 条也与此前原生方案一致；最终以完整模型推理的实测结果为准，没有把中间特征分数当作产品验收。权重、分组验证、预测、脚本和日志见 [最后一层适配证据](final-mlp-adaptation-evidence/training-evidence.json)。本轮再次核对 [产品源码与档案指纹](training-expansion-product-integrity.json)，与 r7 构建时完全相同，因此没有重复运行未发生变化的产品测试或构建。

进一步适配最后注意力层的 query/output 投影与 MLP，保持 key/value、所有更早层和完整证据不变。820 条原生输入的最后一层重放分类全部一致。首个训练实现因 MLX 的单 query 推理算子不支持反向传播而停止；保留失败材料后，改用可微分的分组点积和 softmax，数据、参数网格及选择规则不变。验证选择学习率 0.00003、3 轮；缓存验证为 88/133，完整原生推理为 **87/133**，一条处于舍入边界的分类不同。全 730 条重训后的完整模型开发结果为 **67/90（74.4%）**，90 条与缓存预测一致，仍低于此前 69/90。

另外在同一分组验证集上比较原生模型与适配器的五种全局概率混合权重，最终选到权重 1.0，即纯适配器；旧开发预测逐条相同，不构成新的质量提升。上述模型均不接入生产，也不选择新的独立样本。训练权重、完整预测、算子失败记录与选择协议见 [注意力适配证据](attention-adaptation-evidence/training-evidence.json)、[原协议](attention-experiment-protocol-v1.json) 和 [算子实现修正](attention-experiment-protocol-v2.json)。

随后试跑每请求一条的完整推理，最多允许 4,096 个推理 token，只有模型自行结束推理才选择主题；预先要求前十条全部有效且至少八条正确才扩展。第一条完成并分类正确，第二条耗尽预算，没有有效预测，按规则停止。该结果为 **1/90、complete=false**，不是 1/1 的准确率结论，也未扩展完整运行。脚本、预测、模型与输入清单、日志及指纹保存在 [单条推理试跑证据](single-reasoning-pilot-evidence/manifest.json)。

在原 133 条发布分组开发验证中检查原生模型的候选覆盖，正确标签进入前 1/3/5/8/10 个候选的数量分别为 79/105/115/122/126。仅重排前五个候选的理论上限为 115/133（86.5%），因此没有开展这一受限路径。随后采用完整 31 类逐一判断是否为主要变化的 Yes/No 方法；用预先固定的 ID 哈希选取 20 条开发试跑，全部有效、10 条一致，同样输入的原生方案为 11 条。未达到至少 16 条一致且超过基线的扩展条件，不扩展到 133 或旧 90 条，不进入生产。见 [候选覆盖检查](candidate-coverage-diagnostic-v1.json)、[逐主题判断证据](primary-entailment-evidence/manifest.json)。

定向查看开发分歧时，发现四条旧训练标签与现有主题定义存在明确边界冲突，涉及界面控件与平台、模型支持、多模态的区别。该检查发生在看到开发分歧之后，不能当作独立标签质量估计；原训练标签、开发分数和冻结验收结果均未修改。若继续监督训练，需要另存版本、按冻结定义审核来源，不能在原验证结果上改答案提高分数。见 [训练标签边界检查](training-label-boundary-audit-v1.json)。

这四条也存在于产品的审核登记中，因此另行核对持久化原文后修正了产品主题：Notion 的收起键盘手势、Superwhisper 的模型列表筛选界面、LM Studio 的上下文用量指示器归入 Interface Experience；OpenClaw 新增 Muse Wonder 选择归入 Model Support。旧审核登记完整保留，实验标签与评分不变。r8 更新了 80 个相关档案与派生文件；442 项审核决定、419 张活动审核卡片、25 个能力节点及所有源指纹保持有效。713 项测试与全量档案核查通过；r9 重复刷新为 no-change、0 文件变化。见 [四项产品审核修正](production-review-boundary-corrections-v1.json)、[修正前登记](semantic-reviews-before-boundary-corrections.yaml)、[r8 档案核查](archive-verification-r8.json)、[r8 测试日志](tests-r8-review-boundaries.log)、[r9 幂等结果](refresh-r9-manifest.json)。r9 构建、发布集合与链接核查均已通过；实际 HTML 验证了四条卡片的新主题、审核日期、搜索正文及在已审核时间线中的迁移，也复验了 29 个主题的证据边界和此前 75 条摘要文案修正。见 [r9 构建](build-r9-verification.json)、[发布集合](publication-r9.json)、[全局 HTML](rendered-r9-verification.json)、[四条修正 HTML](boundary-corrections-r9-verification.json)。没有重新抓取来源或更新来源采集时间，没有部署。

更大模型对照使用原版 Qwen3.5-27B 的社区三比特 MLX 转换，仓库 `RepublicOfKorokke/Qwen3.5-27B-mlx-lm-3bit`，revision `214d996c2b4ff199253670b6f52045c7a0e4dd19`。约 11.77GB 的权重已全部下载并通过 SHA256 验证。模型在 11.629 秒内加载，MLX 活动内存为 10.963GiB，已超过这台 16GB M1 Pro 的推荐 GPU 工作集约 10.667GiB；共享提示预填充在 611.6 秒后仍未进入逐条预测，因运行不可行而人工中止，退出码 143。此时全系统 swap 使用约 16,373.75MiB，不能全部归因于该进程。这是共享预填充期间的操作中止，不是预声明的逐条超时，也不是依据标签好坏提前停止。**完成预测 0 条，没有分类质量结果**；原模型、协议和失败记录均保留，没有调用付费推理服务或上传产品内容。见 [下载完成与文件指纹](larger-model-evidence/download-completion.json)、[资源探测记录](larger-model-evidence/runtime-probe-result.json) 和 [操作中止原因](larger-model-evidence/validation-v21-larger-runtime-probe-operator-stop.json)。

随后预先冻结低内存方案，将全部 192 个 MLP gate/up/down 矩阵从已有三比特权重重建为 BF16，再量化到二比特（group size 64）；注意力、embedding、LM head 等其他 1,271 个张量逐字节保留。这是有损的二次量化，不是从官方 BF16 原始权重直接转换。转换用 CPU 逐矩阵完成，约 216.61 秒，总张量字节为 9,632,054,784（8.97GiB），原三比特模型保留。首次资源运行 v22 因分片名不满足 MLX 的 `model*.safetensors` 约定而加载失败，完成预测 0 条；v23 仅在新目录修正命名，所有权重字节、输入、完整提示、解码方法和门槛均不变，旧失败材料保留。资源门槛包括每 64 token 检查、单段 45 秒、共享预填充 240 秒、单条 120 秒、三条平均 60 秒、GPU 峰值不超过 10GiB，以及 90 秒无进度的独立看守。仅资源通过才扩展 133 条开发验证；仅完整验证超过 87 条一致才运行旧 90 条。新独立 180 条仍未选择。见 [量化协议](larger-model-evidence/mixed-quantization-protocol-v1.json)、[转换证据](larger-model-evidence/mixed-model-derivation-v1.json)、[封装修正证据](larger-model-evidence/mixed-model-derivation-v2.json)、[v22 加载失败](larger-model-evidence/validation-v22-mixed-runtime-probe.completion.json) 和 [v23 推理冻结](larger-model-evidence/mixed-inference-freeze-v2.json)。

v23 在共享预填充处理 512/2,889 token 后触发预声明的 240 秒限制，实际段末检查为 241.943 秒，峰值 9.437GiB，完成预测 0 条。小矩阵对照观察到 FP16 运算比 BF16 更快，但不能将其当作全模型性能结论。v24 因此预先固定为运行时 BF16 参数转 FP16、256-token 分段和 256MiB 缓存；权重文件及输入不变，数值结果允许因运算精度不同而变化，仍须完整质量验证。它在第三段耗时 47.233 秒时触发 45 秒限制，处理 768/2,889 token、峰值 9.909GiB，依然是 0 条预测；两次均未扩展到 133 条，也未产生质量分数。见 [v23 资源失败](larger-model-evidence/validation-v23-mixed-runtime-probe.completion.json)、[单矩阵对照](larger-model-evidence/kernel-probe.json)、[v24 协议](larger-model-evidence/mixed-quantization-protocol-v2.json) 和 [v24 资源失败](larger-model-evidence/validation-v24-mixed-runtime-probe.completion.json)。

接着固定更小的 body2 对照：embedding 和 LM head 保持原三比特，其他 496 个量化矩阵采用二比特，其中直接复用 192 个已转换 MLP，额外转换 304 个注意力投影矩阵。预期张量为 8,727,330,304 字节（8.128GiB），模型目录与全部旧记录分开；128-token 分段、128MiB 缓存、运行时 FP16，并把 GPU 峰值上限收紧为 9.5GiB，其余时间与质量门槛不变。此时仍未进行新的独立抽样。见 [body2 冻结协议](larger-model-evidence/body2-protocol-v1.json) 和 [推理冻结](larger-model-evidence/body2-inference-freeze-v1.json)。

body2 转换完成，共 98.91 秒，实际字节数与预估一致；359 个保留张量校验一致。v25 三条资源探测全部有效，共享预填充 52.431 秒、单条平均 3.398 秒、峰值 9.202GiB，符合预先门槛，因此开始完整 133 条开发验证。三条真实输出也已通过生产共用的候选应用函数回放：全部覆盖，审核覆盖、规则回退、未使用预测均为 0，分类输出和来源指纹一致；这只是开发回放，不是全库事务或语义质量验收，也没有把候选包安装到主档案。首次回放在写报告时因相对路径转换报错，失败代码与记录保留，修正后完成。见 [body2 转换](larger-model-evidence/body2-model-derivation-v1.json)、[资源探测](larger-model-evidence/validation-v25-body2-runtime-probe.completion.json)、[应用回放](larger-model-evidence/validation-v25-body2-runtime-application-v2.json)。

v25 的完整验证随后暴露了短输入试跑未覆盖的运行问题：一条 284-token 输入的前向阶段约 92 秒，后续 87/144-token 输入总耗时约 37/64 秒。运行在已保存 6/133 条预测后因资源可行性诊断而操作中止；未达到预声明硬上限，故明确记录为 operator stop，而不是协议自动停止。没有查看标签或计算正确数来决定是否中止，也没有扩展旧 90 条。该运行 complete=false，不提供准确率结论；见 [中止记录](larger-model-evidence/validation-v25-body2-operator-stop.json)、[不完整状态](larger-model-evidence/validation-v25-body2.completion.json)。

v26 固定保留全部 body2 权重，只在共享提示完成后将 16 个标准注意力 KV 缓存转换为八比特（group size 64），循环状态仍为 FP32。资源试跑改为原三条加三条完整输入 JSON 字符数最大的其他旧验证记录，按长度和 ID 确定，不按标签选择；六条平均耗时上限收紧为 30 秒，其他时间与内存上限不变。该缓存精度改变可能影响数值预测，仍须完整质量验证。见 [KV8 协议](larger-model-evidence/body2-kv8-protocol.json) 和 [冻结运行器](larger-model-evidence/body2-kv8-inference-freeze-v1.json)。

v26 在共享提示处理到 2,176/2,889 token 时，段末检测达到 270.619 秒而停止，峰值 8.928GiB、0 条预测。它尚未执行缓存量化，所以不能据此判断 KV8 对输入推理的速度或质量影响。见 [v26 失败记录](larger-model-evidence/validation-v26-body2-kv8-runtime-probe.completion.json)。

v27 预先冻结输出层裁剪：只保留原模型中 31 个允许标签对应的原始权重、scale 和 bias 行，减少 556,167,360 字节（约 0.518GiB），不改变输入或增加权重量化。固定合成隐状态对照共九组；其中 batch=1 和 batch=3 的六组分数完全一致，batch=17 有微小舍入差异，最大 0.00006103515625，全部 argmax 一致。实际分类始终强制 batch=1，该对照不代表真实样本准确率。运行仍保留 v26 的 KV8 方案和同样六条压力输入，质量门槛不变。见 [输出层分数对照](larger-model-evidence/selected-head-probe.json)、[v27 协议](larger-model-evidence/selected-head-protocol.json) 和 [运行器冻结](larger-model-evidence/selected-head-inference-freeze-v1.json)。

v27 的六条压力输入全部通过，平均 3.667 秒、共享预填充 71.730 秒、峰值 8.590GiB；但完整验证再次出现约 27–87 秒的逐条耗时，在 10/133 条预测后操作中止。没有计算正确数或依据标签提前停止，所有材料仍保留。系统检查确认主机为 macOS 14.7.6，而 MLX 的 `set_wired_limit` 文档说明该接口仅对 macOS 15 及以上有用，因此此前调用不能被当作成功固定了权重内存的证据。全系统 swap 与压缩内存的占用也不能全部归因于当前模型。见 [v27 压力试跑](larger-model-evidence/validation-v27-selected-head-runtime-probe.completion.json)、[完整运行中止](larger-model-evidence/validation-v27-selected-head-operator-stop.json)、[系统/API 与零拷贝小数组检查](larger-model-evidence/residency-api-probe.json)。

v28 保留 v27 的全部数值计算，仅测试内存访问策略：为固定模型参数建立经验证的零拷贝 NumPy 视图，在预填充前及每段 GPU 计算结束后读取每 16KiB 页中的一个元素；不修改参数，检查页样本校验值保持不变，读取耗时计入每段运行时间。该方案不修改系统设置，也不依赖当前系统不支持的内存固定接口；小数组验证不代表整模型性能已经改善。输入、六条压力案例、标签、模型数值和全部验收门槛不变。见 [驻留访问协议](larger-model-evidence/residency-protocol.json) 和 [运行器冻结](larger-model-evidence/residency-inference-freeze-v1.json)。

v28 六条压力试跑通过：平均 4.745 秒、共享提示 72.007 秒、峰值 8.590GiB，页样本校验值始终不变。与 v27 同样六条输入相比，主题选择和完整类别概率逐项完全一致；该对照没有使用审核答案，只验证内存访问变化没有改变这些预测。完整 133 条验证已按原门槛重新启动。见 [v28 压力试跑](larger-model-evidence/validation-v28-residency-runtime-probe.completion.json) 和 [数值复验](larger-model-evidence/residency-repeatability-v1.json)。

v28 最终完整完成 133 条验证，逐条平均 2.585 秒、共享提示 55.721 秒、峰值 8.590GiB，未触发停止条件；但严格主主题仅 **8/133（6.0%）** 与未修改标签一致，低于原生 79/133，也未通过超过 87 条的扩展门槛。预测中 54 条为 Agent Mode、50 条为 Memory，明显集中于少数类别。完整 133 条输出经生产共用应用函数回放逐条一致，审核覆盖、回退和未使用预测均为 0，来源指纹保持不变，说明失败已经存在于分类输出阶段。这个对照不能把二比特权重量化、FP16 或 KV 精度中的任何一个单独确定为唯一原因。该模型不进入生产，不扩展旧 90 条，不选择新 180 条。此前最好开发结果 69/90、原独立失败结果 28/90 均保持不变。见 [完整验证结果](larger-model-evidence/validation-v28-residency-result.json)、[运行统计](larger-model-evidence/validation-v28-residency.completion.json)、[133 条应用回放](larger-model-evidence/validation-v28-residency-application.json) 和 [结论与指纹](larger-model-evidence/v28-conclusion.json)。

v29 回到原始三比特参数，仅从 embedding/head 中保留此前使用过的 133 条验证、旧 90 条开发输入、完整提示和特殊 token 的并集，共 3,650 个词表行；专用运行器明确映射原 token ID，不截断证据、不读取答案、不增加量化。其余 1,841 个张量和全部保留行逐字节相同，总张量为 9.942GiB。223 条输入的模板与 token 映射、选定标签行、混合缓存的保存恢复均通过等价性核查；这些检查不代表分类质量通过。资源探测在首次共享提示计算期间连续 90 秒没有进度，按预声明看守终止，总耗时 123.876 秒，**0 条有效预测**。没有扩展 133 条验证或旧 90 条，没有安装候选。见 [词表裁剪协议](larger-model-evidence/original3-compact-protocol-v1.json)、[参数与模板等价性](larger-model-evidence/original3-compact-equivalence-v1.json)、[资源失败](larger-model-evidence/validation-v29-original3-runtime-probe.completion.json) 和 [v29 结论](larger-model-evidence/v29-conclusion.json)。

v30 复用已有的 MLP 二比特、其余三比特权重，在运行时精确保留同一旧输入词表与 31 个标签行；没有再量化或新增模型权重文件。恢复原生 BF16 运算和标准 KV 缓存，保留只读页访问及缓存完整性核查。六条资源试跑全部通过，完整 133 条也有效完成，平均每条 2.298 秒、共享提示 57.988 秒、峰值 9.014GiB。但正确数只有 **33/133（24.8%）**，低于原生 79/133，未通过扩展门槛。133 条输出经生产共用应用函数回放逐条一致，来源指纹不变、未使用审核答案。该版本不运行旧 90 条、不进入产品、不选择新独立样本。见 [v30 协议](larger-model-evidence/mlp2-compact-protocol-v1.json)、[完整结果](larger-model-evidence/validation-v30-mlp2-compact-result.json)、[运行统计](larger-model-evidence/validation-v30-mlp2-compact.completion.json)、[应用回放](larger-model-evidence/validation-v30-mlp2-compact-application.json) 和 [v30 结论](larger-model-evidence/v30-conclusion.json)。

v31 改为逐层加载原始三比特模型，完整保留参数和证据，只共享系统提示前缀，每条输入复制独立的层缓存。先用原生 9B 四比特模型做六条实现对照：首版因新建层默认处于训练模式，六条标签一致但分数不完全一致，严格验证失败；旧脚本与失败结果保留。改为与 MLX 原运行器一致的 `eval()` 后，六条输入的全部 31 类 logits 逐项相同，逐层峰值为 0.224GiB。这是运行实现验证，不是质量分数。原始 27B 随后的六条资源探测全部通过，峰值 0.281GiB；完整 133 条验证在 392.165 秒内完成，峰值 0.492GiB，1,847 个张量指纹和 64 层缓存检查通过。正确数 **92/133（69.2%）**，超过原生 79 条和预声明的 87 条扩展门槛，但未达到最终 90% 目标。133 条经生产共用应用函数回放逐条一致；随后的旧 90 条全部有效完成，正确 **73/90（81.1%）**，超过此前最佳 69/90，仍低于 90% 要求。90 条也通过了同一应用回放，来源指纹不变。最新最佳开发结果因此更新为 73/90；原独立结果 28/90 不变，新独立 180 条仍未选择，候选没有安装。见 [首版等价性失败](larger-model-evidence/layerwise-v1/equivalence.json)、[修正后等价性](larger-model-evidence/layerwise-v2/equivalence.json)、[逐层协议](larger-model-evidence/layerwise-v2/protocol.json)、[133 条结果](larger-model-evidence/validation-v31-layerwise-result.json)、[90 条结果](larger-model-evidence/development-v31-layerwise-result.json)、[应用回放](larger-model-evidence/development-v31-layerwise-application.json) 和 [v31 结论](larger-model-evidence/v31-conclusion.json)。

额外对已完成的 9B 与原始三比特 27B 输出做五种全局概率权重对照，只按 133 条分组验证选择。结果分别为 79、80、87、91、92 条正确，仍选择纯 27B；没有验证提升，因此未生成或评估新的旧 90 条组合结果。它不是新的独立准确率。见 [组合协议与结果](larger-model-evidence/size-ensemble-v1/validation-results.json)。

后续四比特对照已固定为 `mlx-community/Qwen3.5-27B-4bit`，revision `45797d2985a12c55e6473686e9ea91b95e959553`，三个权重分片共 16,054,546,159 字节。初次检查点时仍在下载；协议要求全部公开 SHA256 验证后才允许资源探测，完成记录见下文。它与三比特版本来自不同社区转换，比较结果不能单独归因于量化位宽。文本加载排除原生 MLX 文本运行器不使用的视觉参数，并按原生方法读取每个模块的实际量化格式；修正后的加载器在同样六条 9B 输入上全部 31 类 logits 逐项一致。四比特版本只有完整 133 条正确数 **超过 92** 才扩展旧 90 条；新独立 180 条仍未选择。见 [下载与后续步骤检查点](larger-model-evidence/original4-discovery-v1/checkpoint.json)、[四比特对照协议](larger-model-evidence/original4-discovery-v1/protocol.json) 和 [文本加载器等价性](larger-model-evidence/layerwise-v3/equivalence.json)。

通用离线入口 `_scripts/run_layerwise_classification.py` 已实现完整输入校验、原生模型文件与版本核验、分组资源限制及父进程看守；不会下载权重、安装候选或授予审核。模型清单覆盖全部推理文件和声明的说明文件，拒绝额外未固定的权重。新增的 `source-bound-completion-v1` 凭据绑定运行清单与全部输出，并要求父进程确认正常退出；即使已有完整预测行，失败、缺失或不匹配的凭据也不能打包。旧运行保持兼容。单层时限在每段推理后检查，卡住的算子由独立看守终止；这些检查不是实时系统保证。

同一组六条旧资源样本经新入口实际运行成功，父进程耗时 121.85 秒、GPU 峰值约 0.281GiB。完整输入、提示、全部 31 类条件概率与原 v31 逐项一致；命令行打包和生产共用应用回放均通过，审核登记为空、来源指纹不变。新增代码后的 57 项定向测试及 757 项全量测试通过。见 [六条实跑核查](generic-layerwise-v1/verification.json)、[完成凭据](generic-layerwise-v1/predictions.completion.json)、[应用回放](generic-layerwise-v1/application.json) 和 [代码、协议与测试归档](generic-layerwise-v1/manifest.json)。

随后用同一批原 133 条输入检验多组执行：每组最多 64 条，分成三组，其中 132 条进入模型、1 条沿用已冻结的确定性非事件判断。596.512 秒内完整完成，GPU 峰值约 0.381GiB；133 条的完整输入、全部类别概率和主题均与 v31 逐项相同，打包及空审核登记的生产应用回放全部通过。该回归不是新质量实验，仍对应原 92/133 的开发结果。r11 默认全库离线刷新也已确认 no-change、0 个文件变化、0 条新语义修复。见 [133 条多组核查](generic-layerwise-full-v1/verification.json)、[应用回放](generic-layerwise-full-v1/application.json)、[归档清单](generic-layerwise-full-v1/manifest.json) 和 [r11 刷新](refresh-r11-manifest.json)。r11 构建、发布集合、29 个主题页审核边界、75 条摘要和四条主题修正的实际 HTML 核查均已通过；候选未安装，新 180 条未选择。见 [r11 构建](build-r11-verification.json)、[发布集合](publication-r11.json)、[实际 HTML](rendered-r11-verification.json) 和 [四条修正](boundary-corrections-r11-verification.json)。

随后将完成凭据校验提取为评分与打包共用函数，补齐评分工具只按预测行数判断完整性的遗漏。声明新契约的运行在凭据缺失、退出失败、超时或指纹不匹配时仍保留完整分母和诊断计数，但 `complete` 与 `threshold_met` 均为 false。真实 133 条输出的成功凭据通过；构造的四类失败凭据同时被评分与打包拒绝，正向候选包与调整前逐字一致。62 项定向测试、762 项全量测试通过。r11 之后的源码差异仅为评分脚本、共用凭据校验和相应测试，发布模板与档案不变，因此没有重复构建。见 [实际输出回归与版本边界](completion-scoring-v1/verification.json) 和 [代码与测试归档](completion-scoring-v1/manifest.json)。

三比特 27B 的现有 133 条候选覆盖中，正确标签位于前 1/3/5/8/10 的数量为 92/113/121/124/126；这只是候选重排的理论上限，不是新准确率。查看该开发集 41 条分歧后，另冻结一版通用决策顺序说明，强调具体变化对象、功能修复、界面表现、身份认证、自动执行与服务接入的边界；不插入档案记录或产品特例，不修改旧标签。其完整 133 条验证只有超过 92 条才允许旧 90 条。该提示是观察开发分歧后的调优，不能用于独立验收。见 [候选覆盖](larger-model-evidence/original3-candidate-coverage-v1.json)、[单一提示对照协议](larger-model-evidence/boundary-policy-v1/protocol.json) 和 [运行前冻结](larger-model-evidence/boundary-policy-v1/inference-freeze.json)。该提示对照开始时，四比特模型仍在下载，尚未运行。

该决策说明对照完整运行 436.836 秒、GPU 峰值约 0.530GiB，得到 **91/133（68.4%）**，低于原方案 92 条，没有通过扩展门槛。完整输出与空审核登记的生产应用回放逐条一致，来源指纹不变；因此保留为失败实验，不运行旧 90 条、不接入产品。最好开发结果仍为 73/90，原独立结果仍为 28/90。见 [结果](larger-model-evidence/boundary-policy-v1/validation-result.json)、[应用回放](larger-model-evidence/boundary-policy-v1/validation-application.json) 和 [不扩展的结论](larger-model-evidence/boundary-policy-v1/conclusion.json)。

针对后续全库运行的效率，另做了六条旧输入的批处理实现试验：将多条完整输入右侧补齐后置于独立缓存行，同层一起计算，原权重、前缀与证据保持不变。预先要求与原生 9B 的全部 31 类分数逐项相同。实测六条类别均相同，但最大 logit 差异为 0.1875，严格等价性未通过；因此不扩大、不替换已验证的生产执行，也不放宽误差门槛。原生参考约 24.10 秒，试验执行约 42.23 秒、峰值约 0.415GiB；这组六条结果没有建立全库加速结论。见 [预设门槛](larger-model-evidence/batched-layerwise-v1/verification-freeze.json)、[含完整分数的失败结果](larger-model-evidence/batched-layerwise-v1/equivalence.json) 和 [不扩展的结论](larger-model-evidence/batched-layerwise-v1/conclusion.json)。

- [首轮模型开发结果](local-model-development-v1-result.json)、[冻结输入和模型指纹](local-model-development-v1-predictions.manifest.json)、[原始结构化预测](local-model-development-v1-predictions.jsonl)
- [明确事件判断后的开发结果](local-model-development-v2-result.json)
- [单条请求的开发结果](local-model-development-v4-single-result.json)
- [固定词表的开发结果](local-model-development-v5-symbol-result.json)、[冻结提示与输入](local-model-development-v5-symbol-predictions.manifest.json)、[结构化预测](local-model-development-v5-symbol-predictions.jsonl)
- [有限推理的失败试跑](local-model-development-v6-budgeted-pilot-result.json)
- [案例检索的完整开发结果](local-model-development-v7-retrieval-result.json)、[冻结输入与案例集合](local-model-development-v7-retrieval-predictions.manifest.json)、[结构化预测](local-model-development-v7-retrieval-predictions.jsonl)
- [线性修正开发结果](local-model-development-v8-head-result.json)、[分组验证](local-model-head-v1-validation.json)
- [语义向量修正开发结果](local-model-development-v9-semantic-head-result.json)、[分组验证](local-model-semantic-head-v2-validation.json)、[冻结配置](local-model-development-v9-semantic-head-predictions.manifest.json)、[结构化预测](local-model-development-v9-semantic-head-predictions.jsonl)
- [扩充训练及 MLP LoRA 的完整模型结果](local-model-development-v10-final-mlp-lora-result.json)、[训练与验证证据](final-mlp-adaptation-evidence/training-evidence.json)
- [注意力 LoRA 的完整模型结果](local-model-development-v11-final-attention-lora-result.json)、[概率组合的开发结果](local-model-development-v12-ensemble-result.json)、[训练与验证证据](attention-adaptation-evidence/training-evidence.json)
- [不完整的推理试跑记录](local-model-thinking-pilot-predictions.jsonl)
- [r4 完整源核查](archive-verification-r4.json)、[r5 增量核查](r5-incremental-verification.json)、[r6 增量核查](r6-incremental-verification.json)、[713 项测试日志](tests-semantic-v3.log)
- [r7 完整幂等重跑](refresh-r7-manifest.json)
- [r7 构建与快照核查](build-r7-verification.json)、[发布集合及链接核查](publication-r7.json)、[实际 HTML 核查](rendered-r7-verification.json)、[桌面浏览器核查](browser-r7-verification.json)、[Dify 实际页面截图](browser-r7-dify.jpg)

这一历史阶段曾计划按 [v2 协议](evaluation-protocol-v2.json) 每产品早期、近期各取两张，共 180 张；后续资格审计发现两个分层不足，现由尚未抽样的 [v3 协议](evaluation-protocol-v3.json) 取代其配额设计。原始普通卡片总体、完整失败分母、严格单一标签与 90% 目标保留；分类方案稳定并冻结前仍不选择新样本。

四比特模型现已完成全部下载，三个分片的公开 SHA256 及全部清单文件复验通过。描述器索引了 1,847 个文本张量与 333 个视觉张量；视觉部分约 0.921GB 完整保留，仅按原生文本加载行为排除于推理之外，没有二次量化。六条资源试跑已完整通过，执行约 132.25 秒、GPU 峰值约 0.324GiB，1,847 个文本张量及 64 层缓存完整性核查通过；最终凭据确认正常退出，空审核登记的生产应用回放也逐条一致。完整 133 条验证已启动，质量门槛仍为严格超过 92 条，未安装候选、未选新独立样本。见 [下载完成](larger-model-evidence/original4-ready-v1/download-completion.json)、[张量描述](larger-model-evidence/original4-ready-v1/model-descriptor.json)、[资源与质量协议](larger-model-evidence/original4-ready-v1/original4-layerwise-v1-protocol.json) 和 [运行冻结](larger-model-evidence/original4-ready-v1/inference-freeze.json)。

v32 四比特完整验证随后有效完成，推理约 414.72 秒、父进程观察约 427.68 秒、GPU 峰值约 0.562GiB；1,847 个文本张量指纹与 64 层共享缓存核查通过。正确 **91/133（68.4%）**，低于三比特 92 条，未通过扩展门槛。133 条输出通过空审核登记的生产应用回放，来源指纹不变；没有运行该版本的旧 90 条，没有安装候选。两模型来自不同社区转换，不能把差异直接归因于位宽。见 [v32 结果](larger-model-evidence/validation-v32-original4-layerwise-result.json)、[完成凭据](larger-model-evidence/validation-v32-original4-layerwise.completion.json)、[应用回放](larger-model-evidence/validation-v32-original4-layerwise-application.json) 和 [不扩展结论](larger-model-evidence/v32-conclusion.json)。

另在看到 v32 分数前固定了一项单一输出词表对照：保留全部原有定义、原始规则、合成例子、证据及解码方法，将任意字母代码换为含类别意义的词；两模型的 31 个代码词均验证为互异的单 token。预先约定只按完整 133 条开发结果选择更好的三比特/四比特基线；因此选择三比特，并要求新方案严格超过 92 条才扩展旧 90 条。该方案正在运行，仍属于开发调优，新 180 条未选择。见 [选择规则](larger-model-evidence/natural-labels-v1/selection-plan.json)、[代码词与 token 核查](larger-model-evidence/natural-labels-v1/tokenizer-verification.json)、[选定模型协议](larger-model-evidence/natural-labels-v1/protocol.json) 和 [推理冻结](larger-model-evidence/natural-labels-v1/inference-freeze.json)。

类别词对照完整完成，父进程耗时 407.596 秒、GPU 峰值约 0.506GiB；正确 **90/133（67.7%）**，没有超过基线 92 条，未扩展旧 90 条。完整输出通过生产应用回放，来源指纹不变，候选未安装。见 [结果](larger-model-evidence/natural-labels-v1/validation-result.json)、[应用回放](larger-model-evidence/natural-labels-v1/validation-application.json) 和 [不扩展结论](larger-model-evidence/natural-labels-v1/conclusion.json)。

另在组合评分前冻结三比特与四比特概率的五种全局权重 0/0.25/0.5/0.75/1；相同 133 条分别得到 92/93/94/93/91 条正确，因此固定等权组合。其输出经实际合成、父进程完成凭据和空审核登记的生产应用回放核验，133 条与预先选定组合逐项一致。作为独立的组合候选，它通过超过 92 条的开发扩展门槛后，另冻结旧 90 条协议：复用已有三比特输出，只补齐四比特组件概率，不以四比特单独结果选择候选。旧 90 条最终仍为 **73/90（81.1%）**，没有超过旧最佳，且低于目标；90 条组合输出也通过了同一应用回放，来源指纹不变。四比特单模型的原失败结论保留；没有安装组合候选，没有选择新 180 条。见 [组合权重协议](larger-model-evidence/precision-ensemble-v1/protocol.json)、[133 条选择结果](larger-model-evidence/precision-ensemble-v1/validation-result.json)、[旧 90 条冻结协议](larger-model-evidence/precision-ensemble-v1/development-protocol.json)、[旧 90 条结果](larger-model-evidence/precision-ensemble-v1/development-result.json)、[应用回放](larger-model-evidence/precision-ensemble-v1/development-application.json) 和 [结论](larger-model-evidence/precision-ensemble-v1/conclusion.json)。

后续冻结两阶段方法：先由原生本机 9B 模型生成简短事件判断、变化对象和动作，再由原三比特 27B 模型结合完整原文分类。辅助观察不读取主题答案，始终是可错材料；原始 `input` 的四个字段及完整来源指纹保持不变。模型、提示、输入、代码、辅助输出和各阶段最终完成凭据分别绑定。新方案扩展旧 90 条的门槛预先提升为严格超过 **94/133**；新 180 条仍未选择。

首个观察结构额外要求模型逐字复制支持引文。六条资源试跑均自行结束并生成 JSON，但两条把弯引号改成直引号，违反逐字引用要求，仅 4/6 有效。因此 v1 按原协议失败，没有修复输出、运行第二阶段或扩展完整验证。见 [v1 协议](larger-model-evidence/fact-observation-v1/protocol.json)、[完成凭据](larger-model-evidence/fact-observation-v1/probe-observations.completion.json) 和 [结论](larger-model-evidence/fact-observation-v1/conclusion.json)。

另行冻结的 v2 改由模型返回原文数组编号，程序附上该编号对应的完整原文。六条观察、第二阶段分类和无审核答案的生产应用回放全部通过，最终完成凭据也拒绝了构造的修改后结果。扩展至原 133 条后，观察阶段输出 133 条，其中 3 条编号越界，只有 130 条有效；父进程明确记录失败，第二阶段拒绝使用该结果。没有进行完整分类评分或旧 90 条扩展，没有把 130/133 当成主题准确率。全部原始输出、失败及成功资源试跑均保留。见 [v2 资源核验](larger-model-evidence/fact-observation-v2/probe-verification.json)、[完整观察凭据](larger-model-evidence/fact-observation-v2/validation-observations.completion.json) 和 [不扩展结论](larger-model-evidence/fact-observation-v2/conclusion.json)。

独立冻结的 v3 将模型输出缩减为事件判断、变化对象和动作三个字段，全部原文由程序直接绑定，不再让模型重抄或编号。六条资源试跑以及原 133 条均完整通过，两阶段父进程最终凭据正常；133 条的观察阶段为 231.488 秒、GPU 峰值约 5.066GiB，分类阶段为 839.317 秒、GPU 峰值约 0.497GiB。严格主主题一致为 **95/133（71.4%）**，超过预设的 94 条门槛。相对原等权组合的净增 1 条，实际由 7 条纠正和 6 条回退组成，不能解释为稳定改善。133 条全部通过无审核答案的生产应用回放。见 [v3 冻结协议](larger-model-evidence/fact-observation-v3/protocol.json)、[133 条结果](larger-model-evidence/fact-observation-v3/validation-result.json)、[逐条变化诊断](larger-model-evidence/fact-observation-v3/validation-paired-diagnostic.json) 和 [执行及来源核验](larger-model-evidence/fact-observation-v3/validation-verification.json)。

通过上述门槛后，另冻结旧 90 条扩展与评分协议，直接导入同一份冻结推理函数，保持模型、提示、类别词、完整输入处理和资源限制一致。90 条观察全部有效，耗时 169.884 秒；分类最终正常退出，耗时 605.846 秒、GPU 峰值约 0.541GiB。生产共用评分函数得到 **72/90（80.0%）**，低于旧最佳 73/90，也未达 90% 目标。全部 90 条通过生产打包与空审核登记的应用回放，原样本、旧标签和来源指纹保持一致。因此该候选不接入主档案，新 180 条仍未选择。第二阶段提示中的辅助材料也再次包含完整原文，故本实验不能单独归因于生成式对象/动作观察的效果。见 [旧 90 条协议](larger-model-evidence/fact-observation-v3/development-protocol.json)、[冻结评分协议](larger-model-evidence/fact-observation-v3/development-scoring-protocol.json)、[旧 90 条结果](larger-model-evidence/fact-observation-v3/development-result.json)、[完整回放核验](larger-model-evidence/fact-observation-v3/development-verification.json) 和 [不接入结论](larger-model-evidence/fact-observation-v3/conclusion.json)。

本轮仅新增实验代码与证据，没有修改正式档案、审核登记、分类入口或页面模板。最终指纹核对确认档案与 r11 构建完全一致，r11 之后三个生产代码/测试文件仍匹配最新 762 项测试通过的版本，因此没有重复构建或运行未改变的生产测试，也没有新增浏览器检查。见 [产品完整性](larger-model-evidence/fact-observation-v3/product-integrity.json) 和 [本轮证据清单](larger-model-evidence/fact-observation-v3/evidence-manifest.json)。

随后冻结两阶段观察分类与原三比特/四比特等权组合的五种全局权重。观察分类权重为 0、0.25、0.5、0.75、1 时，原 133 条分别得到 **94、96、94、94、95** 条正确；只按该分组开发集选定 0.25。最终权重为三比特直接分类 37.5%、四比特直接分类 37.5%、两阶段观察分类 25%。超过预设的 95 条门槛后，同一权重在已有旧 90 条输出上得到 **74/90（82.2%）**，成为新的最好开发结果，但仍低于 90% 目标。两套输出均有有效的父进程完成凭据，并通过生产打包与空审核登记的实际应用回放；来源指纹不变。各组件旧 90 条结果在组合前已知，此结果仍是开发调优，不能用于独立验收。候选未安装、新 180 条未选择。见 [组合协议](larger-model-evidence/observation-ensemble-v1/protocol.json)、[133 条结果](larger-model-evidence/observation-ensemble-v1/validation-result.json)、[旧 90 条结果](larger-model-evidence/observation-ensemble-v1/development-result.json)、[结论](larger-model-evidence/observation-ensemble-v1/conclusion.json) 和 [22 个归档文件的指纹清单](larger-model-evidence/observation-ensemble-v1/evidence-manifest.json)。

另冻结单一事件门控规则：仅当已有效完成、来源绑定的观察为 `event=none` 时选择 `skip`，否则保留上述组合主题，`unclear` 不强制改类。原 133 条中改变 2 条预测，正确数下降至 **95/133（71.4%）**，未超过预设的 96 条门槛，因此没有扩展旧 90 条，也没有接入产品。完成凭据与生产应用回放均通过；执行有效不代表质量改善。见 [事件门控协议](larger-model-evidence/event-gate-v1/protocol.json)、[结果](larger-model-evidence/event-gate-v1/validation-result.json)、[不扩展结论](larger-model-evidence/event-gate-v1/conclusion.json) 和 [15 个归档文件的指纹清单](larger-model-evidence/event-gate-v1/evidence-manifest.json)。

接下来选择不同模型家族的 `mlx-community/Ministral-3-14B-Reasoning-2512-4bit`，固定 revision 为 `5f29dd2a57643b321229b4471029b678d4eab00f`。公开权重约 8.42GB，在保留全部现有档案、旧模型和至少 5GiB 磁盘余量的条件下下载；没有上传档案内容，也不以公开 benchmark 推断本产品分类质量。gpt-oss 的三比特仓库额外按权重索引核查，实际被引用的三个分片约 10.95GB，不能把未引用的两个分片当作另一套可运行模型。公开资料与选型证据见 [模型发现记录](larger-model-evidence/ministral-preflight-v1/model-discovery-v3/discovery.json)、[gpt-oss 索引核查](larger-model-evidence/ministral-preflight-v1/model-discovery-v3/gpt-oss-3bit-index-analysis.json) 和 [下载计划](larger-model-evidence/ministral-preflight-v1/model-discovery-v3/download-plan.json)。

此检查点仍在下载权重，**尚未运行 Ministral 推理或产生分类分数**。已经核对其全部 131,072 个 token ID 与原生 Tekken 词表一致，原六条、133 条和旧 90 条的完整提示均能逐字还原；EOS 为 2，原生推理边界为 34/35。分词器版本提示已与实际词表和正则核对，显式兼容参数没有改变原正则。输出解析检查拒绝未结束的推理、多个答案、Markdown 和额外文字。推理将使用本机原生执行，temperature=1、top_p=0.95、逐输入固定种子；保留完整原文与原主题定义，要求模型自行 EOS，最长 3,072 个输出 token、每条最多 300 秒、GPU 峰值上限 10GiB。检查点与下载日志快照见 [准备状态](larger-model-evidence/ministral-preflight-v1/ministral-reasoning-v1/preflight-checkpoint.json)、[分词检查](larger-model-evidence/ministral-preflight-v1/ministral-reasoning-v1/tokenizer-inspection-v3.json) 和 [原生词表核查](larger-model-evidence/ministral-preflight-v1/ministral-reasoning-v1/native-tokenizer-verification.json)。

跟进进程已启动，等待同一个下载任务的最终成功凭据；不重新下载或覆盖旧运行。它将重新核对模型文件后冻结运行协议，先完成六条资源样本与生产应用回放，再允许原 133 条；只有严格超过 **96/133** 且回放有效，才允许同方法扩展旧 90 条。所有失败与缺失仍保留在完整分母中，原始生成 token 另外逐个记录，截断推理不能改成强制类别。该进程不会安装候选或选择新独立 180 条。见 [预先固定的跟进步骤](larger-model-evidence/ministral-preflight-v1/ministral-reasoning-v1/pipeline-plan.json) 和 [32 个静态文件及 4 个日志快照的证据清单](larger-model-evidence/ministral-preflight-v1/evidence-manifest.json)。此阶段再次核对 32,737 个档案文件的快照与 r11 完全一致，生产源码仍匹配最近 762 项测试通过的版本，未重复构建或增加浏览器验证。

Ministral 的所有文件随后完成获取，但原下载任务最终**校验失败**：公开 `model.safetensors.index.json` 仍指向六个未量化分片，仓库实际提供两个量化分片。两个权重文件各自的公开 SHA256 已通过，失败发生在最后的索引对应检查；排队的推理流程正确停止，没有绕过失败凭据。原始索引、全部权重、失败日志及 `complete=false` 凭据均保留，未重新下载或修改模型文件。见 [下载失败结论](larger-model-evidence/ministral-index-recovery-v1/model-discovery-v3/download-conclusion-v1.json) 和 [原始失败凭据](larger-model-evidence/ministral-index-recovery-v1/model-discovery-v3/download-completion.json)。

另行冻结的独立核验重新检查全部 13 个公开文件的 SHA256 或 Git blob SHA1、两个实际 safetensors 的全部数据区间、量化分组和张量形状。原生文本加载器需要的 **927 个张量、40 层**全部齐全，索引中所有文本基础权重均有对应实际张量；额外的量化 scales/biases 也按配置核对。使用未修改的 MLX 原生严格加载成功，父进程正常退出，耗时 11.966 秒，加载阶段 GPU 峰值约 **7.076GiB**。原生加载器枚举实际模型文件，不依赖这个过期索引。228 个视觉或 projector 张量按原生文本行为不参与计算，磁盘字节完整保留；没有验证视觉推理完整性。此独立成功凭据支持后续文本试验，不改写原失败结果，也不代表分类质量通过。见 [张量核验](larger-model-evidence/ministral-index-recovery-v1/ministral-checkpoint-verification-v1/tensor-verification.json)、[最终核验凭据](larger-model-evidence/ministral-index-recovery-v1/ministral-checkpoint-verification-v1/completion.json) 和 [结论](larger-model-evidence/ministral-index-recovery-v1/ministral-checkpoint-verification-v1/conclusion.json)。

采用上述凭据重新冻结的 v2 保持原推理执行、采样和完整提示不变，仅更新模型就绪检查。六条资源试跑全部由模型自行 EOS，但只有 **4/6** 输出格式有效；另外两条附带了解释，没有严格只返回类别代码。六条均未生成原生推理边界。父进程完整记录失败，生产打包也拒绝了该结果，因此没有运行 133 条或旧 90 条，更没有把 4/6 解释为分类准确率。该试跑耗时 83.904 秒，GPU 峰值约 8.375GiB。见 [v2 协议](larger-model-evidence/ministral-index-recovery-v1/ministral-reasoning-v2/protocol.json)、[失败完成凭据](larger-model-evidence/ministral-index-recovery-v1/ministral-reasoning-v2/probe-predictions.completion.json)、[不扩展结论](larger-model-evidence/ministral-index-recovery-v1/ministral-reasoning-v2/conclusion.json) 和 [56 个文件的归档指纹清单](larger-model-evidence/ministral-index-recovery-v1/evidence-manifest.json)。


另行冻结的 v3 在完整提示末尾预填原生 `[THINK]` token，要求模型生成非空推理、关闭边界、单个类别代码及 EOS。首条有效完成，生成 1,237 个 token，随后父进程因可用磁盘跌破原定 5GiB 门槛停止；总耗时 136.074 秒，停止时余量 4,679,516,160 字节。完整六条试跑失败，未扩展 133 条或旧 90 条。该首条只保留作执行数值对照，不能作为完整候选或质量结果。

v4 保持全部完整提示 token、模型、采样、种子与解析函数一致，改为每条重算公共前缀且仅保留一份记录缓存。它在模型加载并完成前缀规划后即触发同一磁盘门槛，耗时 18.502 秒，停止时余量 4,638,212,096 字节；没有生成 token。因此减少缓存驻留在这次条件下仍不够，不能据此断言已定位全部内存或文件缓存原因。两次结果均已验证生产打包拒绝，原始 token、失败凭据和代码全部保留。见 [v3 失败结论](larger-model-evidence/ministral-resource-failures-v1/ministral-reasoning-v3/archive-conclusion-v1.json)、[v4 失败结论](larger-model-evidence/ministral-resource-failures-v1/ministral-reasoning-v4/archive-conclusion-v1.json) 和 [49 个文件的归档指纹清单](larger-model-evidence/ministral-resource-failures-v1/evidence-manifest.json)。


随后单独验证不缓存的逐张量复制。第一次因沙箱不能访问 Metal，尚未读取权重就失败；第二次在具备本机 GPU 访问的环境中，读取至至少 832 个张量后仍因同一磁盘余量门槛停止，耗时 26.864 秒。没有继续重复整模型复制，也没有降低门槛。

已安装的 MLX 提供 `mx.from_dlpack(copy=False)`。4MiB 合成数据证明原始映射、切片和 BF16 位视图共享地址，GPU 运算与 CPU 结果一致，文件字节不变。首个完整模型映射核验随后正确拒绝一处隐式复制：第二分片数据区起于字节 46,534，部分 uint32 数据相对 4 字节边界偏移 2 字节。该失败没有触发资源 watchdog，原始日志和断言全部保留。

新的 v2 预先限定 **818 个已对齐文本张量直接映射，109 个未对齐 uint32 张量显式复制，共 2,742,026,240 字节（约 2.554GiB）**。全部 927 个存储张量与原生模型参数均逐字节 SHA256 相同，地址分别与预定映射或复制存储一致，40 层原生严格加载通过；没有重量化、改变精度或修改任何模型文件。加载核验耗时 67.589 秒，父进程正常退出，无 watchdog，结束时可用磁盘 7,702,589,440 字节。此结果只证明加载与数值存储一致，不代表持续推理或主题质量通过。见 [三次失败与两次成功的 35 文件归档清单](larger-model-evidence/ministral-weight-storage-v1/evidence-manifest.json)、[映射及复制核验凭据](larger-model-evidence/ministral-weight-storage-v1/ministral-mapped-verification-v2/completion.json) 和 [全部张量字节证明](larger-model-evidence/ministral-weight-storage-v1/ministral-mapped-verification-v2/tensor-byte-verification.json)。

据此冻结 v5：全部完整提示 token、采样种子、生成循环、原生 forward、解析函数和资源限制与 v4 一致，只改变权重的存储与读取方式。六条均有效后，还必须逐项复现 v3 已完成首条的全部 1,237 个 token，验证完整权重在推理前后没有改变，并通过生产应用回放，才可运行原 133 条。扩展旧 90 条的门槛仍是严格超过 96/133；新独立 180 条未选择，候选不自动安装。


v5 六条试跑随后也未通过：权重加载、全部字节与地址检查、分词和前缀规划都完成，但第一次原生前向计算尚未完成一个预填块时，父进程因同一 5GiB 磁盘余量门槛停止。总耗时 87.942 秒，停止时可用磁盘 3,370,950,656 字节；没有生成任何 token、完成任何一条预测或进入 1,237-token 数值比较。加载核验成功与持续推理失败分别记录，不以成功子步骤覆盖整体失败。没有运行 133 条或旧 90 条。见 [v5 失败结论](larger-model-evidence/ministral-mapped-reasoning-v5/ministral-reasoning-v5/resource-failure-conclusion.json) 与 [归档指纹清单](larger-model-evidence/ministral-mapped-reasoning-v5/evidence-manifest.json)。下一方向是单独冻结的逐层直接分类；它将属于不同方法，不修复或续接失败的推理输出。


逐层直接分类先完成原生数值诊断：使用未改变的原始第 0、39 层、完整 embedding、norm 和 131,072-token 输出头，比较原生两层模型与逐层执行。初版因缓存指纹没有处理标量元数据而失败，修复仅限指纹处理，失败代码与日志保留。新版两组完整词表输出共 **262,144 个分数逐位相同，最大绝对误差 0**；耗时 24.009 秒，GPU 峰值约 1.059GiB。该诊断支持分块、掩码、位置缩放、前缀缓存隔离及完整输出头的实现一致性，不能替代 40 层全模型质量验证。见 [数值对照](larger-model-evidence/ministral-layerwise-numerics-v1/ministral-layerwise-equivalence-v2/comparison.json)、[成功凭据](larger-model-evidence/ministral-layerwise-numerics-v1/ministral-layerwise-equivalence-v2/completion.json) 与 [包含失败版本的归档清单](larger-model-evidence/ministral-layerwise-numerics-v1/evidence-manifest.json)。

新的直接分类协议保留原主题定义、合成例子和完整证据，读取 40 个原生层并计算完整词表 logits，最后在原 31 个单 token 类别代码中取最大值。它不生成推理或声称 EOS，也不续接任何失败推理。每批必须核对全部 927 个存储张量和原生参数、40 层共享前缀缓存；六条完整并通过生产回放后才运行原 133 条。GPU 上限 3GiB、磁盘余量门槛 5GiB，扩展旧 90 条仍要求严格超过 96/133。


逐层直接分类随后完整完成六条资源试跑和原 133 条验证。六条父进程耗时 78.047 秒、实际推理约 62.120 秒，GPU 峰值约 0.400GiB。133 条父进程耗时 223.346 秒、实际推理约 207.463 秒，GPU 峰值约 0.507GiB；其中 132 条由模型分类，1 条沿用原有确定性 non-event 分支。每批全部 927 个存储张量和原生参数、40 层共享前缀缓存核验通过，两套结果均通过实际生产打包与空审核登记的应用回放。严格主主题结果为 **68/133（51.1%）**，低于现有最好 96 条，没有通过扩展门槛，因此不运行该版本的旧 90 条、不接入档案。见 [直接分类结果](larger-model-evidence/ministral-direct-layerwise-v1/ministral-direct-layerwise-v1/validation-result.json)、[完整执行及质量结论](larger-model-evidence/ministral-direct-layerwise-v1/ministral-direct-layerwise-v1/conclusion.json)、[生产回放核验](larger-model-evidence/ministral-direct-layerwise-v1/ministral-direct-layerwise-v1/validation-verification.json) 与 [39 文件归档清单](larger-model-evidence/ministral-direct-layerwise-v1/evidence-manifest.json)。

在新模型的 133 条分数文件产生前，另固定其与原观察组合的全局权重为 0、0.25、0.5、0.75、1，不按具体记录分配权重。对应正确数依次为 **96、91、90、78、68**；按原规则选中的权重为 0，即保留原组合。没有任何新组合超过 96 条，所以没有生成新组合候选、补算新模型的旧 90 条或改变原有开发成绩。条件类别概率也不解释为校准后的置信度。见 [提前冻结的权重与选择规则](larger-model-evidence/ministral-family-ensemble-v1/ministral-family-ensemble-v1/selection-plan.json)、[全部五种结果](larger-model-evidence/ministral-family-ensemble-v1/ministral-family-ensemble-v1/validation-result.json)、[不扩展结论](larger-model-evidence/ministral-family-ensemble-v1/ministral-family-ensemble-v1/conclusion.json) 和 [6 文件归档清单](larger-model-evidence/ministral-family-ensemble-v1/evidence-manifest.json)。

本轮最终完整性核对再次确认 32,737 个档案文件与 r11 构建快照一致，快照 SHA256 仍为 `cbfbc1502462a1b340433c276d217a62e498155af1a68da5506c697413e88fd2`；三个此前调整的生产代码/测试文件仍匹配 762 项测试通过的版本。没有新增生产变更、发布候选或修改审核登记，故未重复构建、浏览器检查或未改变的生产测试。见 [完整性核验](larger-model-evidence/ministral-direct-layerwise-v1/ministral-direct-layerwise-v1/product-integrity.json)。本轮所有下载失败、加载失败、数值检查失败、成功执行和较差质量结果均已分开保留；原独立冻结的 28/90 与 90% 目标不变。

后续在当前最好观察组合上重新检查候选覆盖：原 133 条的前五个类别覆盖 125 条，再固定加入 `skip` 与 `uncategorized` 后覆盖 127 条。这与早期原生模型前五个候选只覆盖 115 条的情况不同，为一次新的受限比较提供了依据。两者都只是已知开发记录的候选覆盖上限，不能报告为分类准确率。见 [当前候选覆盖诊断](larger-model-evidence/shortlist-classifier-v1/observation-ensemble-error-diagnostic-v2.json) 和 [加入固定边界类别后的覆盖](larger-model-evidence/shortlist-classifier-v1/shortlist-coverage-v2.json)。

据此预先冻结 `shortlist-classifier-v1`：保留原始四字段完整输入，从已完成的观察组合取前五个类别，固定加入两个边界类别，最多七个候选；按输入与类别名的 SHA256 排序，隐藏原排名和分数。使用未改变的 Qwen3.5-27B 三比特模型、原生 64 层和公共主题定义，以原 31 个类别 token 的 logits 在候选内选取并归一化。它不生成推理、不声称模型 EOS，也不修复此前失败的输出。本次提示省去了 36 个合成例子，故属于新提示方法，不能称为与原提示完全一致。候选构造不读取标签，确定性非事件分支保持原样。见 [冻结协议](larger-model-evidence/shortlist-classifier-v1/shortlist-classifier-v1/protocol.json)。

六条资源试跑与原 133 条均完整完成，父进程正常退出，没有触发资源 watchdog；原始权重文件、每批 64 层共享前缀缓存、完整输入及生产打包应用回放均通过。六条耗时 141.879 秒、GPU 峰值约 0.278GiB；133 条耗时 1,769.236 秒，其中实际推理约 1,746.784 秒、GPU 峰值约 0.658GiB。133 条包含 132 条模型分类和 1 条原有确定性非事件，全部保留在分母中。

严格主主题结果为 **93/133（69.9%）**，相对原 96 条纠正 9 条、回退 12 条，未通过严格超过 96 条的扩展门槛。因此该独立方法没有运行旧 90 条，也未接入主档案。见 [完整质量结果](larger-model-evidence/shortlist-classifier-v1/shortlist-classifier-v1/validation-result.json)、[逐条变化对照](larger-model-evidence/shortlist-classifier-v1/shortlist-classifier-v1/validation-paired-diagnostic.json)、[执行与回放核验](larger-model-evidence/shortlist-classifier-v1/shortlist-classifier-v1/validation-verification.json) 和 [不扩展结论](larger-model-evidence/shortlist-classifier-v1/shortlist-classifier-v1/conclusion.json)。

在上述质量结果产生前已经另行冻结全局组合规则，新候选权重依次为 0、0.25、0.5、0.75、1。完整结果分别为 **96、96、94、94、93**，平局选较小权重，故最终选择 0，即保留原观察组合。没有任何新组合严格超过 96 条，没有物化新组合候选或补算其旧 90 条组件。此前最好旧开发结果 **74/90（82.2%）** 与最好分组开发结果 **96/133（72.2%）** 均不变。见 [提前冻结的组合规则](larger-model-evidence/shortlist-ensemble-v1/shortlist-ensemble-v1/selection-plan.json)、[五组完整结果](larger-model-evidence/shortlist-ensemble-v1/shortlist-ensemble-v1/validation-result.json) 和 [组合结论](larger-model-evidence/shortlist-ensemble-v1/shortlist-ensemble-v1/conclusion.json)。

本次共归档并核对 56 个文件的 SHA256，包含冻结输入、候选材料、完整输出、回放、诊断和执行代码。归档工具在 MLX 环境中导入生产依赖的两次失败也另行保留；之后在原生产环境调用同一快照函数完成核查，没有改变模型输出或生产代码。32,737 个档案文件再次与 r11 快照一致，生产源码仍匹配最近 762 项测试通过的版本，故没有重复构建或新增浏览器检查。见 [50 文件候选实验清单](larger-model-evidence/shortlist-classifier-v1/evidence-manifest.json)、[6 文件组合清单](larger-model-evidence/shortlist-ensemble-v1/evidence-manifest.json) 和 [产品完整性](larger-model-evidence/shortlist-classifier-v1/shortlist-classifier-v1/product-integrity.json)。P0 的 90% 质量目标仍未通过，新独立 180 条仍未选择，原冻结的 28/90 结果不变。

下一项实验改用语义检索案例。固定训练池为原发布分组中的 597 条：561 条真实档案、36 条合成教学记录。真实训练记录的来源指纹与原始档案一致，训练发布与原 133 条验证发布完全分离；已知四条标签争议均不在训练池中。检索还逐查询排除同一记录、同一发布和规范化后相同的完整引文。所有查询仍为已知的原 133 条和旧 90 条，没有选择新独立样本。

本机已有的 BGE-base-en-v1.5 用 CPU float32 编码完整四字段输入；长记录按 480 token 分段，全部分段按 token 数加权后归一化，没有截断。固定取三个余弦相似度最高的合格案例，相似度相同时按记录 ID 排序，查询标签不参与检索。第一版完成向量计算后，在输出合成例子元数据时因其没有档案来源指纹而失败；原代码、向量、日志与失败凭据全部保留。单独冻结的 v2 仅明确合成例子的 `kind=synthetic`、`source_sha256=null`，没有为它们伪造档案来源；输入、模型、分段、排序与 k 均保持一致。

v2 完整处理 820 个输入、823 个分段，最长原始输入 860 token；父进程耗时 23.636 秒，模型计算及检索耗时 19.245 秒。独立按查询逐项复算 669 个案例选择，记录、顺序和相似度均通过；共排除 9 次同发布候选，最终引用合成例子 4 次。原 133 条的前 1、2、3 个近邻同主题覆盖分别为 **45、62、75**，这是检索诊断，不能当成分类准确率，也不用于事后改变 k 或挑选案例。见 [检索协议](larger-model-evidence/dense-retrieval-v2/dense-retrieval-v2/protocol.json)、[完整执行凭据](larger-model-evidence/dense-retrieval-v2/dense-retrieval-v2/completion.json)、[来源与排序复算](larger-model-evidence/dense-retrieval-v2/dense-retrieval-v2/verification.json)、[覆盖诊断](larger-model-evidence/dense-retrieval-v2/dense-retrieval-v2/diagnostic.json) 和 [含失败版本的 23 文件归档清单](larger-model-evidence/dense-retrieval-v2/evidence-manifest.json)。

`dense-example-classifier-v1` 已另行冻结：使用相同原版 Qwen3.5-27B 三比特模型和完整公共主题定义，将三个完整案例放在当前记录之前；提示明确相似材料不一定同类，案例不能作为当前记录的事实证据。固定的 36 条合成例子段落被替换为检索案例，全部 31 个类别仍可选择，没有候选范围限制。六条资源试跑完整通过，父进程耗时 179.674 秒、GPU 峰值约 0.316GiB，原始权重、64 层共享前缀缓存和生产应用回放均有效。见 [分类协议](larger-model-evidence/dense-example-preflight-v1/dense-example-classifier-v1/protocol.json) 和 [试跑核验](larger-model-evidence/dense-example-preflight-v1/dense-example-classifier-v1/probe-verification.json)。

本检查点记录于 2026-11-11：同一进程已启动完整原 133 条，但尚未结束或生成质量分数。它仍需严格超过 **96/133** 且生产回放通过，才可扩展旧 90 条。另在新分数产生前冻结了 0、0.25、0.5、0.75、1 五种全局组合权重和平局规则，不能按记录分配权重。当前没有安装候选、修改旧标签或选择新 180 条。检查点只归档冻结文件和已结束的六条试跑，没有把仍写入的日志当作完整结果。见 [组合选择计划](larger-model-evidence/dense-example-preflight-v1/dense-example-ensemble-v1/selection-plan.json)、[运行检查点](larger-model-evidence/dense-example-preflight-v1/dense-example-classifier-v1/preflight/checkpoint.json) 和 [28 文件试跑清单](larger-model-evidence/dense-example-preflight-v1/evidence-manifest.json)。

该检查点再次核对 32,737 个档案文件与 r11 快照相同，生产源码仍匹配最近 762 项测试通过的版本；没有新增生产构建或浏览器检查。见 [检查点产品完整性](larger-model-evidence/dense-example-preflight-v1/dense-example-classifier-v1/preflight/product-integrity.json)。最好旧开发分数 74/90、最好分组开发分数 96/133 及原冻结结果 28/90 均保持不变，P0 仍未全部通过验收。

上述同一进程随后完整结束原 133 条：父进程耗时 1,442.712 秒，实际推理约 1,420.550 秒、GPU 峰值约 0.697GiB；132 条模型分类加 1 条原有确定性非事件全部保留在分母中。所有原始权重文件、每批 64 层共享前缀缓存、来源绑定和最终生产应用回放均通过，没有资源 watchdog 中止。严格主主题结果为 **86/133（64.7%）**，其中相对现有组合纠正 7 条、回退 17 条，未达到扩展门槛。见 [完整结果](larger-model-evidence/dense-example-classifier-v1/dense-example-classifier-v1/validation-result.json)、[逐条变化](larger-model-evidence/dense-example-classifier-v1/dense-example-classifier-v1/validation-paired-diagnostic.json)、[执行与回放核验](larger-model-evidence/dense-example-classifier-v1/dense-example-classifier-v1/validation-verification.json) 和 [不扩展结论](larger-model-evidence/dense-example-classifier-v1/dense-example-classifier-v1/conclusion.json)。

预先冻结的语义案例权重 0、0.25、0.5、0.75、1 分别得到 **96、95、90、86、86**，选中的权重仍为 0；没有物化新组合候选或补算旧 90 条组件。见 [五组结果](larger-model-evidence/dense-example-ensemble-v1/dense-example-ensemble-v1/validation-result.json) 和 [组合结论](larger-model-evidence/dense-example-ensemble-v1/dense-example-ensemble-v1/conclusion.json)。检索案例本身的同产品倾向另存为诊断：原 133 条的 399 个案例中，328 个来自同一产品，89 条查询的三个近邻全部来自同一产品。该结果是关联观察，不能单独证明分类回退的原因，也没有据此改写本次方法。见 [检索背景诊断](larger-model-evidence/dense-example-classifier-v1/dense-retrieval-context-diagnostic-v1.json)。

最终新增归档 57 个文件并核对源文件与副本 SHA256；32,737 个档案文件仍与 r11 一致，生产源码仍匹配最近 762 项测试通过的版本。没有重跑未改变的生产测试或构建，也没有新增浏览器验证。见 [51 文件分类实验清单](larger-model-evidence/dense-example-classifier-v1/evidence-manifest.json)、[6 文件组合清单](larger-model-evidence/dense-example-ensemble-v1/evidence-manifest.json) 和 [最终产品完整性](larger-model-evidence/dense-example-classifier-v1/dense-example-classifier-v1/product-integrity.json)。原标签、原冻结的 28/90、最好旧开发 74/90 与最好分组开发 96/133 均保持不变，90% 的质量目标仍未通过。

针对同产品倾向，又预先冻结一次受控的检索输入对照：BGE 只读取完整标题与全部引文，省去产品名和发布标题这两个检索特征；原始四字段、来源指纹、训练标签、597 条训练池、发布与引文排除规则及 k=3 均保持不变，后续分类若启动仍必须接收完整四字段。新试验在查看结果前要求：最近邻同主题至少 50/133，且前三近邻含同主题至少 90/133，才允许启动新的分类试验。这只是检索可行性门槛，不是降低或替代 P0 的 90% 分类目标。见 [冻结对照协议](larger-model-evidence/dense-retrieval-content-v1/dense-retrieval-content-v1/protocol.json)。

本次 CPU 运行完整处理 820 个输入、822 个分段，最长投影文本 840 token；父进程耗时 19.457 秒，计算与检索耗时 14.988 秒。全部投影文本 token 被覆盖，原四字段输入与前版逐项相同；来源指纹和 669 次案例选择的独立复算通过。前 1、2、3 个近邻同主题覆盖为 **49、64、69**，对应前版 **45、62、75**。最近邻略有改善，但前三近邻覆盖下降，且两个预设条件均未满足，因此不运行新的 27B 分类、不扩展旧 90 条。不能由此前的同产品相关性推断省去产品背景就会改善分类。见 [运行凭据](larger-model-evidence/dense-retrieval-content-v1/dense-retrieval-content-v1/completion.json)、[对照结果与门槛判定](larger-model-evidence/dense-retrieval-content-v1/dense-retrieval-content-v1/diagnostic.json)、[完整来源与排序核验](larger-model-evidence/dense-retrieval-content-v1/dense-retrieval-content-v1/verification.json) 和 [27 文件归档清单](larger-model-evidence/dense-retrieval-content-v1/evidence-manifest.json)。冻结前的脚本语法检查失败也已保留；当时没有创建协议或开始推理，修正不涉及已冻结的方法或结果。该对照没有改变正式档案、原评分标签、独立评估协议或既有准确率结论。
## 低维类别偏移诊断 v1

此前的隐藏状态线性修正与最后层适配都没有改善旧开发结果。本次只检验一个更小的参数化方法：在已有 9B 的 31 个类别 logits 上，各加一个全局偏移后取最大值；不引入产品规则、记录特例或隐藏状态权重。全部输入来自原 597 条训练材料，其中 561 条真实档案、36 条合成教学例子。133 条开发验证不参与拟合或正则化选择；旧 90 条不重新评分。见 [运行前冻结的协议](offset-calibration-evidence-v1/results/protocol.json)。

五折按来源发布分组，只对 561 条真实档案计算折外分数；合成例子始终只进训练。原有确定性非事件继续保留在评分分母，但不参与偏移拟合。对恒等基线和五个固定 L2 强度进行比较，按折外正确数、NLL、较强正则化的顺序选取。预先要求折外净增至少 8 条，再在原 133 条中至少达到 84 条，才允许准备独立冻结的 27B 后续实验；这些是可行性门槛，不是 P0 的 90% 验收线。

训练折外选择了 L2=0.1，从 337/561 增至 347/561。用全部训练材料拟合后，先保存 133 条预测再评分，结果仍为 **79/133**，相对原 9B 恰好纠正 1 条、回退 1 条。第二道门槛未通过，因此停止这条路径，不扩展 27B、旧 90 条或新的独立样本。不能据此断言同一方法在 27B 上一定无效，但现有证据不足以支持增加该项推理。见 [交叉验证](offset-calibration-evidence-v1/results/cross-validation.json)、[固定权重](offset-calibration-evidence-v1/results/fitted-offsets.json)、[验证结果](offset-calibration-evidence-v1/results/validation-result.json) 和 [停止结论](offset-calibration-evidence-v1/results/conclusion.json)。

计算使用 CPU float64 NumPy 与显式阻尼 Newton 求解，未安装依赖。梯度与 Hessian 的数值差分检查通过；另一个脚本独立复算了 3,366 个折外预测、133 个验证预测，并核对 26 次非恒等拟合在原训练数据上的梯度残差均不超过 1e-9。694 条真实训练及验证记录均已在上一轮排除集合中，没有新增陌生样本。见 [数学检查](offset-calibration-evidence-v1/results/math-verification.json) 和 [独立复核](offset-calibration-evidence-v1/results/independent-verification.json)。

本次属于缓存分数诊断，没有运行模型或生产应用回放。原缓存已记录量化计算形状造成的数值差异，不能把这个诊断当作新的原生模型准确率结论。共归档 19 个文件，并核对 4 个已有输入档案；首次归档因历史证据目录未包含 features.npz 而失败，原脚本及失败记录保留，随后复制并核验了原始完整特征文件，未修改任何计算结果。见 [归档清单](offset-calibration-evidence-v1/evidence-manifest.json)。生产代码和正式档案未改动，未重复运行未变更的生产测试或构建。原冻结 28/90、最好旧开发 74/90、最好分组开发 96/133，以及独立 180 条的配额约束均保持不变。

## 官方来源可补充性与 v3 验收设计

2026-11-11 对配置中的 DeepSeek API、Granola 官方更新端点做了只读 GET，响应保存在隔离的实验目录。首次普通沙箱因 DNS 无法解析而失败；随后有网络访问的读取返回 HTTP 200。第二版比较报告误用了已合并发布记录中不存在的 body 字段，失败结果保留。第三版完全使用已保存响应离线解析，并找到早期原始抓取进行正文复核，没有因报告代码修正重复抓取或修改产品数据。

DeepSeek API 的 22 次发布、Granola 的 25 次发布，稳定 ID、当前档案中的元数据及保存的解析正文全部对应；47 份正文逐字节一致。最新公告日期仍分别为 2026-10-17、2026-09-02。两个配置端点没有可补充的新增发布或正文变化，因此不能靠本次更新填满 v2 的两个缺额。这个结论仅覆盖已配置的官方更新端点，不代表产品没有未列出的变化，也没有更新产品页的采集时间。见 [官方来源结论](official-source-readiness-evidence-v1/official-source-readiness-v3/conclusion.json)、[历史正文及数量复核](official-source-readiness-evidence-v1/official-source-readiness-v3/verification.json) 与 [含两次失败的 34 文件清单](official-source-readiness-evidence-v1/evidence-manifest.json)。

在定位历史抓取时，路径检索额外暴露了 7 条旧记录的标题，其中 5 条原本不在排除集合中。已保留原登记备份并补登记这 5 条；补充登记从 1,131 增为 1,136 条，合并排除从 1,561 增为 1,566 条。普通记录中的合格数相应变为 13,106，两个稀疏层仍各只有 1 条。没有按这些标题挑选验收记录。见 [暴露记录与补登记](official-source-readiness-evidence-v1/official-source-readiness-v1/exclusion-registration.json)。

v2 从未抽取新样本或产生新标签，故在查看任何新记录之前另行预声明 v3 配额。原始普通总体、退休记录分母、产品/时期划分、层内抽样种子、单一标签规则及原 90% 目标都不变。先给每层 min(2,合格数) 个名额，再将缺少的两个名额分配给仍有至少 3 条合格记录的层；分配只按预先固定的“种子、产品、时期”哈希排序，且两个名额分属不同产品，不读取记录内容、旧主题、标签或预测。

| v3 配额 | 分层数 | 样本数 |
| --- | ---: | ---: |
| 每层 1 条：DeepSeek API 近期、Granola 近期 | 2 | 2 |
| 每层 2 条 | 86 | 172 |
| 每层 3 条：Midjourney 早期、Codex CLI 近期 | 2 | 6 |
| 合计 | 90 | 180 |

配额不同会影响直接平均的产品权重，因此 v3 要求两个门槛同时满足：原始准确率至少 **162/180**；各层正确数除以该层配额后，对全部 90 层等权平均，也至少 **90%**。后一口径令每个产品权重仍为 1/45、每个产品/时期权重仍为 1/90。缺失、无效、未决或失败都按错误计入两个分母。报告原始比例的描述性 Wilson 区间和各层计数，并明确它不等于加权估计的置信区间或按全库卡片数加权的准确率。

独立复核重新计算了原总体的全部 90 个层，确认每个配额均有足够记录；采用有理数核对每个产品的权重及双门槛，并验证“原始比例达标但等权比例未达标”和相反情况都会失败。这些只是算术构造例子，不是模型评估结果。见 [v3 协议](evaluation-protocol-v3.json)、[配额表](independent-evaluation-design-v3/allocation.json)、[独立复核](independent-evaluation-design-v3/verification.json)。

当前仍然禁止选择记录：分类器、输入清理、主题定义、模型、最终应用路径及完整来源/排除指纹须先冻结。任何当前指纹或资格数量变化都需在抽样前重新核对；不允许在看到新样本标签或分数后改配额、换种子或重抽。v2 文件和原冻结的 28/90 保留为历史证据，v3 不改写此前失败，也不把开发结果当成独立通过。

上述设计检查点在评分工具工作开始前再次通过只读复核，见 [检查点复核日志](evaluation-tooling-v3/prior-design-verification.log)。该阶段没有修改生产代码或产品档案，也没有新增模型推理或语义准确率改善。后续排除登记有变化，原脚本中的“当前登记指纹”已不再适用，不能用重写历史文件来使其通过；当前核对命令见下文。

## v3 评分与应用回放工具

新增 `_scripts/replay_semantic_classification.py`，在独立标签审阅前保存生产共用 helper 的只读应用回放。它要求覆盖全部冻结输入，有来源绑定的成功 completion 凭据，并核对完整四字段输入、原始证据、应用输出和代码指纹。回放不传入编辑审核；审核覆盖、规则回退和未使用预测必须全部为零。输出只写新文件，不安装候选包或改写档案。

`_scripts/score_semantic_classification.py` 的 v3 路径接收协议、配额、原总体、排除快照、发布源及上述回放。它先验证文件指纹，再从原始普通总体划分时期、核对全部 45 产品／90 层／180 条样本的成员与配额；标题、产品名称和记录类型也不能偏离原总体。按精确有理数同时检查原始正确率与等层正确率，记录各层分母、缺失和无效数量。`skip` 仍按一条预测参加计分，不能从分母移除；带 `validation_error` 的批次按无效预测处理。

标签必须绑定样本与已保存回放的 canonical JSON 指纹。成功运行凭据缺失或失效、回放过期、标签绑定缺失时，诊断分数仍可展示，但 `complete` 和最终 `threshold_met` 为 false。绑定 v3 设计的样本不能降级到旧单门槛路径。指纹只证明内容对应，不能证明审核先后、盲审、随机抽样或独立人工批准；当前工具也不执行最终分类器冻结。操作顺序与参数见 [仓库使用说明](../../../README.md)。

24 项新增合成测试覆盖两个门槛分别不足、缺失／过期／失败预测、凭据和标签绑定错误、配额和来源漂移、有限总体方差、非事件分母及 CLI 全链路。这些全部使用虚构产品与记录，不是新的验收样本。与既有模型和候选测试合计 **74 项通过**；全量 **786 项通过（95.06 秒）**。另用既有开发输出回放 133 条及 90 条，包含分别 4 条、7 条 `skip`，应用结果逐条保持一致；旧 90 条评分与改动前评分器完全相同，仍为 **74/90**。见 [定向测试](evaluation-tooling-v3/targeted-tests.log)、[全量测试](evaluation-tooling-v3/full-tests.log)、[旧路径兼容与回放结果](evaluation-tooling-v3/legacy-compatibility.json)。

这次最初的 `git status --short` 输出包含档案文件名。为避免把已暴露标题当成未见材料，保守覆盖可见前后区段的 246 个卡片／发布路径，并将相关发布的原始卡片一并排除，共对应 737 条原记录，其中 572 条是新增排除。原登记完整备份；补充登记从 1,136 增为 1,708 条，合并排除从 1,566 增为 2,138 条，普通记录合格数从 13,106 降为 12,676。这里没有查看新的原文、标签或预测，也没有计算记录的抽样哈希。见 [登记前备份](evaluation-tooling-v3/development-exclusions-before-status-exposure.json) 和 [暴露范围与补登记结果](evaluation-tooling-v3/status-exposure-reconciliation.json)。

重新核对后的 v3 仍使用原总体、原时期划分和两个种子；每层配额、180 总数、45 产品权重及两个 90% 目标全部不变。DeepSeek API／Granola 近期仍各 1 条，Midjourney 早期／Codex CLI 近期仍各 3 条，其余各 2 条，全部数量足够。旧协议与旧配额原样保留，当前文件另存。只读复核命令：

```bash
.venv/bin/python docs/acceptance/p0-semantic-evidence-2026-11-10/evaluation-tooling-v3/reconcile_status_exposure.py --check
```

本轮修改的是评分工具、测试和开发证据。32,737 个正式档案文件仍与 r11 构建快照完全一致；新增／改动代码恰为三个评分／回放模块和一个测试文件，已通过上述全量测试。见 [工具与档案核验](evaluation-tooling-v3/verification.json)、[代码及证据归档清单](evaluation-tooling-v3/evidence-manifest.json)。归档后的只读复核为 `.venv/bin/python docs/acceptance/p0-semantic-evidence-2026-11-10/evaluation-tooling-v3/verify_tooling.py --check`，不会运行推理或改写既有结果。

没有运行新的模型推理、选择独立样本、安装候选、刷新产品或新增浏览器检查。原冻结 28/90、最好旧开发 74/90、最好分组开发 96/133 保持不变；90% 的独立质量验收仍未通过。P0 还需要更可靠的分类方案、最终冻结及独立验证，不能用这次工具测试替代。

## 训练标签源文诊断 v2 与十项产品审核修正

既有本机模型、案例检索和低维校准均未达到 90% 的独立目标。此前四条标签边界冲突都不在 561 条真实训练记录中，因此本次先核对训练材料是否还存在系统性分歧，而不是重跑同样模型。只使用原训练分组中的 561 条真实记录，全部已在独立验收排除集合内；133 条验证、旧 90 条开发和 36 条合成例子不进入本次审阅。

查看内容前冻结诊断协议：按旧标签分层，每类最多三条，以新的训练审阅种子确定顺序，共 88 条；展示产品、日期、完整标题、完整引文及来源发布标题，隐藏旧主题、模型输出与理由。为每条先保存一个主主题、源文理由及“明确／需要进一步裁定”状态，再比较旧标签。原有标注历史无法被展示方式抹去，因此这只是 Codex 辅助的开发诊断，不是独立盲审或人工签字。见 [预声明协议](training-label-audit-v2/pilot/protocol.json)、[冻结判断](training-label-audit-v2/pilot/source-only-labels.json)。

结果为 **12 条明确分歧、9 条待裁定**，达到预先设定的至少 9 条明确分歧才扩大审阅的门槛。剩余判断并非自动被认证为正确；12/88 也不能当作全库标签错误率。源文复核确认全部 88 条输入与原始记录、发布上下文和完整四字段指纹相同。见 [逐条比较](training-label-audit-v2/pilot/comparison.json)、[源文检查](training-label-audit-v2/pilot/source-verification.json)。

其中十条具有当前有效的产品审核登记，且仍沿用与原文边界不符的旧主题，已单独修正产品登记；这不修改训练或验证标签：

| 原主题 | 修正后主题 | 记录数与依据 |
| --- | --- | --- |
| Account and Access | Artifact Creation | 1：Lovable 生成的应用登录界面，不是 Lovable 自身登录 |
| Safety and Privacy | Interface Experience | 1：打开系统权限设置的界面修复，没有改变权限规则 |
| Account and Access | Enterprise and Administration | 1：工作区邀请过期与组织成员加入政策 |
| Music Generation | Model Support | 1：Seed Audio 1.0 命名模型的可用性，音乐只是输出能力之一 |
| Apps and Integrations／Reliability and Performance | Other changes | 2：混合发布摘要包含多个独立主题，不能作为一个明确主题事件 |
| Voice and Audio | Editor Experience | 1：在视频编辑环境中调整已有素材音量的编辑控件 |
| Collaboration | Interface Experience | 1：已共享笔记新增导航视图，没有新增共享权限 |
| Presentation Creation／Image Generation | Files and Data | 2：导出保真度与编辑后图片入库，不是新生成能力 |

十条均重新与当前持久化卡片、原始来源指纹及发布上下文核对；其余 432 项审核决定的值不变，原登记完整保留。r12 刷新更新 155 个档案和派生文件；r13 再次刷新为 no-change、0 文件变化。全量 **786 项测试通过（100.55 秒）**。档案核验确认 6,008 次发布、21,587 张活动卡片、105 个已退休原记录、442 项审核决定、419 张活动审核卡片及 25 个能力节点均保持预期；原始身份、引文、路径和采集时间无变化。见 [原审核登记](training-label-audit-v2/semantic-reviews-before.yaml)、[十项修正](training-label-audit-v2/production-corrections.json)、[r12 刷新](training-label-audit-v2/refresh-r12-manifest.json)、[r13 幂等检查](training-label-audit-v2/refresh-r13-manifest.json)、[全量测试](training-label-audit-v2/tests-r12.log) 和 [全库来源核验](training-label-audit-v2/archive-verification-r13.json)。一次读取刷新清单的断言误以为成功状态叫 success，实际状态为 published；这是检查脚本假设错误，刷新本身成功，失败说明另存，没有修改或重跑该次刷新来掩盖错误。

根据已通过的诊断门槛，另行冻结全 561 条真实训练材料的源文审阅协议。原 88 条判断直接继承，不在比较旧标签后改写；剩余 473 条按固定顺序审阅，不展示旧标签或预测。r13 历史检查点已完成 **220/561 条**，其中 29 条标记为需要进一步裁定，余下 341 条未完成。该检查点新增 132 条判断尚未与旧标签比较。必须完成全部源文审阅并另行冻结训练方法与歧义处理规则，才能采用新版训练标签或进行训练；本检查点没有新模型推理或拟合。见 [完整审阅协议](training-label-audit-v2/full-audit-checkpoint/protocol.json)、[继承的 88 条判断](training-label-audit-v2/full-audit-checkpoint/inherited-judgments.json)。收尾时的最后进度为 252 条，另存于 [最终审阅归档](cleanup-2026-11-11/final-training-audit-status.json)，没有改写本节的历史证据。

r13 构建及发布集合核验通过：27,921 个 HTML 页面、938,113 处内部链接，搜索索引集合与活动档案一致。十条修正的实际页面、描述、搜索正文和审核时间线均逐条通过；两条混合摘要退出具体主题的已审核时间线，其源文件继续保留。另复核 29 个主题的候选隔离与能力证据边界、原六例以及 75 条摘要文案。这里检查了实际生成 HTML，没有新增浏览器交互验证。见 [构建记录](training-label-audit-v2/build-r13-verification.json)、[发布集合](training-label-audit-v2/publication-r13.json)、[十条实际 HTML](training-label-audit-v2/corrected-html-r13.json)、[全局渲染边界](training-label-audit-v2/rendered-r13-verification.json)。

源文诊断、r13 训练审阅检查点、十项产品修正、构建和验证代码均已归档，见 [完整核验](training-label-audit-v2/verification.json)、[证据清单](training-label-audit-v2/evidence-manifest.json)。旧 `training-label-audit-v2/verify_audit.py --check` 在清理前再次通过；清理后其部分输入已进入压缩归档，不能直接按旧路径重跑。当前只读复核改用 `.venv/bin/python docs/acceptance/p0-semantic-evidence-2026-11-10/cleanup-2026-11-11/verify_cleanup.py --check`，不恢复模型、环境或中间构建。评分工具阶段的 `verify_tooling.py --check` 固定的是修正前 r11 产品快照，不能再用它要求当前产品保持 r11 字节不变；原检查点及归档副本不修改。

没有选择新独立样本，也没有计算独立验收种子的记录排序；本次两个种子仅用于已知训练记录的展示顺序。原 28/90、74/90、96/133 结果和旧标签保持不变，不能把人工式编辑修正或训练标签分歧当作新的自动分类准确率。P0 的独立 90% 目标仍未通过。
