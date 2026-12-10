# Horizon 每日速递 - 2026-12-10

> 从 103 条内容中筛选出 10 条重要资讯。

---

**科技新闻**
1. [Datasette 新插件用 llama.cpp 本地运行 Qwen 模型](#item-tech-news-1) ⭐️ 7.0/10
2. [Earshot：约 290 MB 语音转写模型可在浏览器本地运行](#item-tech-news-2) ⭐️ 7.0/10
3. [Gemini API 预览会话中途指令与工具更新](#item-tech-news-3) ⭐️ 7.0/10
4. [研究称 AI token 支出趋平，杰文斯悖论或减弱](#item-tech-news-4) ⭐️ 7.0/10
5. [AI 2027 报告核查：能力预测大体兑现，社会影响失准](#item-tech-news-5) ⭐️ 7.0/10
6. [InfiX-V1 开源：209B 总参数、14B 激活，宣称百万美元预训练](#item-tech-news-6) ⭐️ 7.0/10
7. [EvoRepair 让 Agent 跨漏洞复用修复经验，称修复率达 90.46%](#item-tech-news-7) ⭐️ 7.0/10
8. [中国电信发布 285B 参数星辰 Xing4.1-Preview](#item-tech-news-8) ⭐️ 7.0/10
9. [NSA 呼吁立即加速后量子加密迁移，细节仍不明](#item-tech-news-9) ⭐️ 7.0/10
10. [Google 推出 Gemini 工作智能体，Minis 进入预览](#item-tech-news-10) ⭐️ 7.0/10

---

## 科技新闻

<a id="item-tech-news-1"></a>
### [Datasette 新插件用 llama.cpp 本地运行 Qwen 模型](https://simonwillison.net/2026/Dec/9/running-local-llms/) ⭐️ 7.0/10

Simon Willison 演示了 Datasette 的新插件 datasette-llama-server：它调用 llama.cpp 的 llama-server 子进程来提供本地模型服务，并可通过 Datasette Agent 直接向模型提问。演示中，他用 Qwen 3.5 4B（2.7 GB）和 Qwen 4 35B-A3B（58.8 GB）浏览 Datasette 中的数据、回答问题，并用 Datasette Apps 构建了一个自定义仪表盘。模型安装完成后，整个流程可完全离线运行；启动命令通过 uvx 同时加载 datasette-apps、datasette-llama-server-mac、datasette-agent 和 Datasette。

rss · Simon Willison · 12月9日 23:56

**「背景」** llama.cpp 提供的 \`llama-server\` 可以在本机加载模型文件，并以子进程形式提供推理服务；Datasette 通过插件把这类本地服务接入其数据浏览与操作界面。此次演示使用 Qwen 3.5 4B（2.7 GB）和 Qwen 4 35B-A3B（58.8 GB）两个本地模型，模型文件安装完成后即可离线运行。

**「实际影响」** 对于希望避免把数据发送给云端 API 的 Datasette 用户，这个插件提供了一条在模型下载完成后完全离线查询数据和构建仪表板的路径。不过演示依赖 datasette-llama-server-mac 包，并需要准备 2.7 GB（Qwen 3.5 4B）或 58.8 GB（Qwen 4 35B-A3B）的模型文件，采用前应核对本地存储和运行内存。

**标签**: `#Datasette`, `#local LLMs`, `#llama.cpp`, `#Qwen`, `#data analysis`

---

<a id="item-tech-news-2"></a>
### [Earshot：约 290 MB 语音转写模型可在浏览器本地运行](https://simonwillison.net/2026/Dec/8/earshot/) ⭐️ 7.0/10

Robert Wittams 将约 933 MB 的 Cohere Transcribe 2 Nano 移植到 ONNX 并量化为 4 位，把体积压缩到约 290 MB；由此做出的 Earshot 演示已能在浏览器中执行实时语音转写。Simon Willison 表示，该 Hugging Face Spaces 演示在他的 iPhone 上通过 Mobile Safari 成功加载并运行。目前公开的是演示而非成品应用，量化后的准确率、延迟和离线可靠性尚无独立测量。

rss · Simon Willison · 12月8日 22:38

**「背景」** Simon Willison 在前一天的帖子中已让 Cohere Transcript 2 Nano 在 Mac 上实现实时转写，但该模型体积仍有 933MB，按常规判断难以在浏览器 WebAssembly 中舒适运行。Earshot 的关键变化是把同一模型导出为 ONNX 并做 4 位量化，将体积压到约 290MB，从而使浏览器端实时推理成为可演示的能力。

**「影响」** 对希望避免把音频上传到服务器的开发者来说，这个演示提供了一条可直接试用的本地推理路径，但浏览器需支持 WebAssembly，且首次要加载约 290 MB 的模型。量化对识别质量的影响和移动端性能尚未披露，采用前需要自行验证。

**标签**: `#speech-to-text`, `#on-device ML`, `#ONNX`, `#model quantization`, `#browser inference`

---

<a id="item-tech-news-3"></a>
### [Gemini API 预览会话中途指令与工具更新](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-mid-conversation-updates/) ⭐️ 7.0/10

Google 在 Gemini API 和 Gemini Platform 的 Interactions API 中预览了会话中途更新系统指令与工具的能力。开发者可在某一轮传入上一轮的 previous\_interaction\_id，并在 user\_input 之前加入 system\_input 步骤，从而追加指令或增删函数工具，无需改写顶层 system\_instruction 或 tools，使之前对话仍可复用提示缓存。新指令与顶层系统指令并行生效，冲突时以最新指令为准；工具更新目前仅支持函数工具，不支持 MCP 服务器工具。该功能处于预览阶段，Google 表示中途系统指令不单独收费。

rss · Google AI Blog · 12月3日 18:00

**「背景」** 在 Gemini 等大模型 API 中，提示缓存（prompt cache）会复用对话前缀已处理的 token，从而降低重复处理整段历史带来的费用与延迟。系统指令和工具声明通常位于提示的开头，因此以往要在会话中途更改规则或工具，就只能改动这些顶层内容，导致缓存失效、模型重新处理全部历史。开发者过去的两种绕行做法——把新指令塞进用户消息，或重写系统指令与工具列表——分别牺牲了指令权威性和缓存命中。

**「影响」** 对长时运行的代理，开发者可在鉴权后动态开放写操作工具、在下游故障时禁用工具，并保持前缀缓存有效；但应用仍须在后端对每次函数调用做授权，且不应把不可信的外部或终端用户内容放入 system\_input。

**标签**: `#Gemini API`, `#AI agents`, `#prompt caching`, `#system instructions`, `#developer tools`

---

<a id="item-tech-news-4"></a>
### [研究称 AI token 支出趋平，杰文斯悖论或减弱](https://techcrunch.com/2026/12/09/ais-jevons-paradox-may-be-losing-steam/) ⭐️ 7.0/10

TechCrunch 12 月 9 日援引 Citadel Securities 与企业管理支出平台 Ramp 的数据报道，自 7 月下旬以来，AI token 总支出基本持平，尽管 token 消费量增长 89%、每 token 平均价格下降 47%，这削弱了以杰文斯悖论为依据、为大规模 AI 基础设施投资辩护的逻辑。Ramp 数据还显示，企业采用 AI 首年支出月均增长 23.6%，到第 18 个月降至 6.8%；一年内近 70% 的企业使用多家供应商，约 8% 每月更换供应商。11 月，OpenAI 的 token 支出下降 6.2%，Anthropic 增长 5.5%，所有模型供应商合计仅增长 0.6%。开源模型仅占企业支出的 1%（不含自托管），但 Ramp 首席经济学家认为，其更大影响是限制头部厂商的定价能力；文章称 AI 需求并未减弱，但 AI 公司能从需求中获得多少收入仍不确定。

rss · TechCrunch AI · 12月9日 20:04

**「背景」** 杰文斯悖论指的是，资源使用效率提高、单位成本下降，反而可能刺激更多消耗，使总支出不降反升。AI 行业一直借用这一逻辑来论证：即便 token 价格持续下跌，由此带来的需求增长也足以支撑芯片和数据中心的巨额投入。

**「影响」** 对计划继续扩建算力的 AI 公司和基础设施投资者而言，Ramp 与 Citadel Securities 的数据意味着不能再把“用量增长必然带来收入增长”当作默认前提：自 7 月底以来 token 总支出持平，尽管消费量增长 89%、平均单价下降 47%，而企业采用 18 个月后支出增速已从首年的月均 23.6% 降至 6.8%。因此，扩产和采购决策应按实际 token 支出、客户留存和多供应商迁移情况（近 70% 企业在一年内使用多家供应商，约 8% 每月更换）进行压力测试，而不是只按消费量外推。

**标签**: `#AI economics`, `#Jevons paradox`, `#token pricing`, `#enterprise AI`, `#AI infrastructure`

---

<a id="item-tech-news-5"></a>
### [AI 2027 报告核查：能力预测大体兑现，社会影响失准](https://www.technologyreview.com/2026/12/09/1151901/ai-2027-report-checked-if-on-track/) ⭐️ 7.0/10

MIT Technology Review 在 2026 年 12 月 9 日发布的核查称，AI Futures Project 于 2025 年 4 月发布的《AI 2027》在领先实验室收入、AI 全球用电、数据中心年度支出以及黑客与编码能力等“数字”上大体准确，但在预测这些变化的社会、经济和监管反应上表现较差。报告作者 Daniel Kokotajlo 表示进度“大致在轨道上”，核心能力甚至超前：数学领域的任务时长大致已“冲向无穷”，黑客能力也可能早于原预测——他把 Hugging Face 遭黑客攻击视为提前发生的例子。独立追踪者 Johannes Haus 将情景拆成 66 个可检验假设，称直到几周前现实进展约为 70%；METR 2026 年 11 月的估计则称，借助 AI 工具，Anthropic 改进模型的速度约为 2024 和 2025 年的两倍，Kokotajlo 据此认为比原计划提前约五个月。核查同时指出数据质量不足：METR 的分析大量依赖 Anthropic 提供且部分被删节的证据和员工自报的生产率提升，而早先随机试验曾出现开发者自感快 20%、实际慢 19% 的反差。

rss · MIT Technology Review AI · 12月9日 14:54

**「背景」** “AI 2027”是美国非营利研究机构 AI Futures Project 于 2025 年 4 月发布的预测报告，主笔为前 OpenAI 研究员 Daniel Kokotajlo。报告以虚构前沿实验室 OpenBrain 及其中国竞争对手 DeepCent 的叙事，具体预测 AI 在编程、生物武器、机器人等方向的能力进展，并以“协商放缓”或“失控竞赛导致人类灭绝”两种结局收尾。

**「影响」** 对用《AI 2027》校准风险时间线的人而言，这次核查意味着应把可量化的能力预测与监管、社会反应预测分开看；尤其是“研究自动化加速”这类关键判断，目前仍缺少不依赖实验室自报数据的独立测量。

**标签**: `#AI forecasting`, `#AI risk`, `#AI progress`, `#technology analysis`

---

<a id="item-tech-news-6"></a>
### [InfiX-V1 开源：209B 总参数、14B 激活，宣称百万美元预训练](https://mp.weixin.qq.com/s?__biz=MzIzNjc1NzUzMw==&amp;mid=2247967985&amp;idx=1&amp;sn=f262a4b79ab4d020176dc6ec571a81eb) ⭐️ 7.0/10

量子位报道称，InfiX 团队开源了 InfiX-V1，并同时开放数据和训练框架；该模型采用 MoE 架构，总参数 209B、激活参数 14B，团队宣称其预训练成本约为 100 万美元。按照文章引用的官方技术报告，InfiX-V1-base 在覆盖语言推理、知识、数学与代码的 23 项中英文基准上平均得分 80.59，单位算力智能产出（IPC）为 2.54。模型使用 PACE 渐进式扩展训练范式和 InfiGrow 生长机制，经过四次扩展后达到 42 层、288 个路由专家加 1 个共享专家；上述性能与成本数据均来自 InfiX 方面，尚未获得独立验证。

rss · 量子位 QbitAI · 12月7日 04:06

**「背景」** 混合专家（MoE）架构把模型参数拆成多个专家，每次前向只激活其中一部分，因此会出现“总参数”与“激活参数”两个口径；InfiX-V1 的 209B-A14B 即指总参数 2090 亿、激活参数 140 亿。传统预训练通常从第一天就按最终规模搭好全部参数，在简单语料阶段容易造成算力闲置；该文称 InfiX 采用 PACE/InfiGrow，让模型在训练中横向增加专家、纵向增加层数，以降低达到同等损失所需的算力。

**「对本地化部署的影响」** 对企业而言，如果官方所称的模型、数据和训练框架全部开源属实，这就提供了一条在自有环境中训练、评测和部署模型的路径，使数据敏感型团队不必只依赖外部 API。不过，209B 总参数、14B 激活参数的 MoE 仍意味着可观的算力与工程投入，而且百万美元成本和基准成绩目前都出自厂商自述；采用前应复现评测，并核算数据、训练和推理的总成本。

**标签**: `#InfiX-V1`, `#open-source LLMs`, `#mixture-of-experts`, `#pretraining cost`, `#model training`

---

<a id="item-tech-news-7"></a>
### [EvoRepair 让 Agent 跨漏洞复用修复经验，称修复率达 90.46%](https://mp.weixin.qq.com/s?__biz=MzIzNjc1NzUzMw==&amp;mid=2247967801&amp;idx=3&amp;sn=61bcc5e83d1f1a4ba1b14dce043518f5) ⭐️ 7.0/10

南京理工大学、南京大学和慕尼黑工业大学的研究团队提出 EvoRepair，让 AI Agent 把先前漏洞修复中成功和失败的经验记录下来，并复用到后续漏洞上。该方法不改换模型，也不微调权重。团队称，在基于 GPT-5-mini、包含 430 个漏洞的实验中，EvoRepair 修好了 389 个漏洞，修复率为 90.46%；论文已被 ICSE 2027 录用（第一轮接收率为 5%，119/2375），代码已开源。上述结果来自团队自述，现有材料未提供独立验证或详细方法，因此 90.46% 应视为作者报告值。

rss · 量子位 QbitAI · 12月6日 09:51

**「背景」** 自动化程序修复通常把每个漏洞当作独立任务：由模型生成候选补丁，再用测试或验证信号筛选。此前提升修复率主要靠换更强模型、增加工具、拉长上下文或多轮尝试，修复经验并不会在漏洞之间迁移。

**「影响」** 对自动化漏洞修复的研究者和开发者而言，EvoRepair 提供了一条不依赖更换模型或微调、转而依靠可复用经验库提升修复率的路线，且已开源的代码可用于复现和在新漏洞集上验证。实际采用前仍需核对其在其他模型和漏洞类型上的表现，因为当前 90.46% 并非独立评测结果。

**标签**: `#AI agents`, `#automated program repair`, `#vulnerability repair`, `#experience reuse`, `#ICSE`

---

<a id="item-tech-news-8"></a>
### [中国电信发布 285B 参数星辰 Xing4.1-Preview](https://mp.weixin.qq.com/s?__biz=MzIzNjc1NzUzMw==&amp;mid=2247967801&amp;idx=1&amp;sn=323e982da0e784a950bfd4824a4b9b59) ⭐️ 7.0/10

中国电信在生态大会上正式发布星辰大模型 Xing4.1-Preview：总参数 2850 亿、激活参数 170 亿，支持百万 Token 上下文，主打 Coding 与长程 Agent 任务，并称完全使用 8192 张升腾芯片训练。文章引用此前 SuperCLUE 的成绩称，该模型在代码与智能体场景中均进入前三。量子位凭中国电信提供的内测权限，在 ZCode 中调用 API 实测了 2D 游戏开发、3D 微缩景观与机械相机拆解、模拟宽带故障诊断、3.6 万条经营数据分析，以及 592 个文件代码仓库中的 Bug 修复等场景；其中在模拟网络运维任务中，模型给出的故障根因与预设一致。上述结果均来自厂商提供的内测环境，属于自测，尚未经独立第三方验证。

rss · 量子位 QbitAI · 12月6日 09:51

**「背景」** 星辰大模型并非首次亮相：Xing4.1-Preview 此前已因“纯用 8192 张升腾训练”的 285B 模型在 AI 圈引发关注，此次是在中国电信生态大会上正式发布。发布前，SuperCLUE 公布的成绩显示它在代码和智能体场景进入前三，这为理解其主打 Coding 与长程 Agent 的定位提供了参照；但榜单成绩与现场演示都不等同于可复现的独立评测。

**「对运维与开发者的实际影响」** 对运营商类用户而言，Xing4.1-Preview 展示的能力落点是网络排障这类多步 Agent 任务：在量子位搭建的模拟环境中，它需自行调用工具、串联拓扑与日志定位根因；但该测试使用的是预设故障根因和人工构造的数据，尚无生产网络验证，接入真实运维系统前仍需自行验证诊断准确率和配置回退等风险控制。开发者侧目前只能像量子位一样向中国电信申请内测、在 ZCode 中调用 API 试用，文中未披露正式开放时间与定价。

**标签**: `#large language models`, `#China Telecom`, `#Ascend`, `#coding agents`, `#model release`

---

<a id="item-tech-news-9"></a>
### [NSA 呼吁立即加速后量子加密迁移，细节仍不明](https://www.theverge.com/ai-artificial-intelligence/1052977/the-transition-to-post-quantum-cryptography-is-urgent-but-confusing) ⭐️ 7.0/10

美国国家安全局（NSA）于 12 月 2 日发布公告，呼吁“立即加速向后量子密码学迁移”，称前沿 AI 公司近期的发现影响了部分在用密码系统的安全；OpenAI 与 Anthropic 随后罕见联合确认，两家公司各自发现了互联网部分加密的弱点，但均未披露技术细节。NIST 原有路线图要求高风险系统在 2030 年前迁移、更广泛目标为 2035 年，英国、欧盟、加拿大和澳大利亚也有类似时间表。专家告诉 The Verge，加速迁移确有必要，但 NSA 的详细建议实际上与以往相同，只是语气更强，因此“立即”究竟意味着什么、能否更快完成仍不清楚。

rss · The Verge AI · 12月9日 17:34

**「背景」** 后量子密码学旨在改用据信连量子计算机也难以攻破的数学问题，以替代当前广泛使用、理论上可被足够强大的量子计算机破解的加密体系。多年来，美国国家标准与技术研究院（NIST）的路线图设想高风险系统在 2030 年前完成迁移、更广泛的目标为 2035 年，英国、欧盟、加拿大和澳大利亚也提出过类似时间表。

**「实际影响」** 对正在制定迁移计划的企业而言，最直接的后果是拿不到可操作的威胁细节：安全团队无法据此判断哪些算法或系统已受影响，只能按既有 NIST 时间表优先处理高风险系统、长期敏感记录（如医疗、法律、金融）以及硬编码在设备中的密码模块；后者意味着银行等机构还需更换硬件，而不只是推送软件更新。

**标签**: `#post-quantum cryptography`, `#cybersecurity`, `#AI research`, `#cryptography policy`, `#technology industry`

---

<a id="item-tech-news-10"></a>
### [Google 推出 Gemini 工作智能体，Minis 进入预览](https://www.theverge.com/tech/1052532/google-gemini-ai-agent-work-minis) ⭐️ 7.0/10

Google 于 12 月 9 日开始全球分阶段推出面向工作的 Gemini 智能体，覆盖 Google Workspace 及 Slack 等连接服务。该智能体在云端运行，可读取用户的邮件、文档和日历信息来执行任务，并支持跨设备提交和查看结果。Google 同时宣布可创建专用“Minis”智能体；目前先以预览形式推出团队版，该版本拥有专用 Workspace 账号，可在 Google Chat 和 Docs 中使用，个人版及跨 Chat、Docs 和邮件的多用户协作将在未来几周推出。Gemini 智能体称专为 Gemini 4 Neon 模型打造，但也支持其他 Gemini 模型及第三方模型，现已支持 Claude Opus 5.5 和 Sonnet 5.5，OpenAI 模型将于下周进入预览。

rss · The Verge AI · 12月9日 14:30

**「背景」** Gemini agent 属于“代理式”AI：与只生成回答的聊天助手不同，它接受任务后可在云端调用已连接的 Google Workspace 数据（如邮件、文档、日历）以及 Slack 等服务来执行。可定制的 Minis 则把同一代理机制限定到特定职能或团队范围内，这是理解此次发布中个人代理与团队代理分层的前提。

**「影响」** 对于已使用 Workspace 的组织，团队版 Minis 可凭专用账号在 Chat 和 Docs 中参与协作，但个人 Minis 与跨 Chat、Docs、邮件的多用户协作尚未开放，依赖这些能力的工作流程需等待后续发布。

**标签**: `#Google Gemini`, `#AI agents`, `#Google Workspace`, `#enterprise AI`

---

