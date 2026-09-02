# baseline MQM v2 逐接缝明细

- prompt v2 SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f`
- selected model: `gpt-5.6-luna`
- model parameters: `{'max_completion_tokens': 1200, 'max_retries': 0, 'reasoning_effort': 'medium'}`
- chains (C): 46
- members (M): 93
- scoring coverage: 46/46
- baseline mapping coverage: 93/93

## Coverage

| document | chains | MQM status |
|---|---:|---|
| ABB-zh | 2 | ELIGIBLE |
| AramcoWorld-en-v2 | 4 | ELIGIBLE |
| CERNCourier-en | 0 | N_A_NO_CHAIN |
| Courier-en | 13 | ELIGIBLE |
| Courier-zh | 13 | ELIGIBLE |
| FD-en-v2 | 3 | ELIGIBLE |
| HuaweiTech-zh | 0 | N_A_NO_CHAIN |
| ITU-zh | 1 | ELIGIBLE |
| Vogue-en | 0 | N_A_NO_CHAIN |
| WIPO-zh | 2 | ELIGIBLE |
| bull-zh | 5 | ELIGIBLE |
| fd-zh | 3 | ELIGIBLE |

### ABB-zh / chain-095b1aa7f1e19057e3dc9db59c95b21fd134530429301de9843d698a485b612e / column

Source refs: p8#6 → p8#8

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> ABB DynafinTM 解决方案包括一个摆线螺旋 桨,配备单独控制的垂直叶片。其主要元件 是一个主电机,该电机为一个以 30-80rpm ABB DynafinTM 配置高度较低,让设计者 能 够轻 松 优 化 船舶 布 局。 该 概 念 提供 了 前所未有的推进效率,在开放水域可高达 85%。与常规螺旋浆相比,Dynafin 的效 率提升了 22%。ABB DynafinTM 运行速度 适中,且受作用模式和低压脉冲影响,产 生的振动较低,噪音较小,在提高舒适度 的同时,能最大限度地减少水下辐射噪声 (URN) 的影响。

拼接译文：

> The ABB DynafinTM solution includes a cycloidal propeller equipped with individually controlled vertical blades. Its main component is a main motor that operates at 30-80 rpm. The ABB DynafinTM configuration is lower in height, allowing designers to easily optimize the ship's layout. This concept offers unprecedented propulsion efficiency, reaching up to 85% in open water. Compared to conventional propellers, Dynafin's efficiency is improved by 22%. The ABB DynafinTM operates at a moderate speed and, influenced by the mode of action and low-pressure pulses, produces lower vibrations and noise, enhancing comfort while minimizing the impact of underwater radiated noise (URN).

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “influenced by the mode of action” is understandable but somewhat awkward; “due to its operating principle” would be more natural and precise.

### ABB-zh / chain-49a472b4f3e376de3009143504fc3b308a521d3ade4242b1289a2664b5d4efbe / column

Source refs: p9#10 → p9#11

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 800xA Simulator What-if 系统源自 ABB 的 研究项目“Augmented Operator”{v1},将:{v1}帮助控制室操作员避免紧急情况,例如高 压跳闸情况。

拼接译文：

> The 800xA Simulator What-if system originates from ABB's research project 'Augmented Operator' {v1}, which aims to:{v1} help control room operators avoid emergency situations, such as high-pressure trip scenarios.

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/style / minor: “将” expresses that the system will help operators, whereas “which aims to” shifts this to an intended objective; additionally, the colon after “aims to” is mildly awkward in English.

### AramcoWorld-en-v2 / chain-2fdc629098b368a5549ad774712af197e48445ad1aaf933d2d06a399b54bbbed / column

Source refs: p5#7 → p5#8

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Since opening fully in 2018, Saudi Arabia’s Haramain high-speed railway has achieved what the Ottoman-era Hijaz Railway never did: a direct rail connection between Makkah and Madinah, dramatically reducing journey times for millions of Hajj pilgrims. In a very different technological and political era, it nevertheless echoes one of the central ambitions behind the original project: shrinking distance across the Hijaz.

拼接译文：

> 自2018年全面开通以来，沙特阿拉伯的哈拉曼高速铁路实现了奥斯曼时代的希贾兹铁路从未做到的事情：在麦加和麦地那之间建立了直接的铁路连接，大幅缩短了数百万朝圣者的旅程时间。尽管在一个截然不同的技术和政治时代，它仍然呼应了原始项目背后的一个核心目标：缩短希贾兹地区的距离。

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### AramcoWorld-en-v2 / chain-ced962d095728c72f1495e9dfc8b3a16ba4691653a9ea410de936dd5571597ed / page

Source refs: p6#10 → p7#1

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> “The railway workers had to overcome many technical difficulties,” writes Nicholson. These, iron- ically, also included a scarcity of water along much of the route south of the Hauran and a severe shortage of locally available fuel sources.

拼接译文：

> 尼科尔森写道：“铁路工人必须克服许多技术困难。”这些困难，具有讽刺意味的是，还包括沿途水资源的稀缺。哈乌兰以南的路线以及当地可用燃料资源的严重短缺。

打分：adequacy=2 / fluency=2 / coherence=1 / penalty=5

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The period incorrectly breaks the phrase after “水资源的稀缺”; “哈乌兰以南的路线” is left as a fragment and is not correctly attached to the water scarcity, while the fuel shortage remains awkwardly coordinated.

### AramcoWorld-en-v2 / chain-0e9e454369face054c25b0b46a56c580e23b4fbf7d6fff9fcb672fa91a11eeb2 / column

Source refs: p6#3 → p6#4

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> The railway was expected to serve three functions. Politically, Abdul Hamid wanted to connect the pe- riphery of Ottoman territory back to the center, where his control was strongest. Militarily, the railway would act as a bulwark against European imperial- ism, allowing for reinforcement of defensive positions on the Mediterranean and Red seas. Religiously, it would replace the traditional Hajj camel caravan to Makkah and Madinah. By reducing the pilgrim- age from 40 days—one way—to as few as three in a carriage, the sultan stood to gain much-needed legitimacy in trying times.

拼接译文：

> 铁路预计将发挥三种功能。在政治上，阿卜杜勒·哈米德希望将奥斯曼帝国的边缘地区与中心连接起来，那里他的控制力最强。在军事上，铁路将作为抵御欧洲帝国主义的防线，使得在地中海和红海的防御阵地能够得到加强。在宗教上，它将取代传统的朝觐骆驼商队前往麦加和麦地那。通过将朝圣的单程时间从40天缩短到最多仅需三天，苏丹在艰难时期将获得急需的合法性。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “传统的朝觐骆驼商队前往麦加和麦地那”和“最多仅需三天”略显生硬；“最多”在此处不如“最少”自然。

### AramcoWorld-en-v2 / chain-c5ab439211e30c132149720a26b2d73967812e1f7fc8b9912798303fb4322465 / column

Source refs: p9#4 → p9#5

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Shifting to the mechanisms of state control, Benjamin Claude Brower’s essay on “name regulation” in Algeria stands out for its chilling analysis of the quieter mechanisms of imperial pow- er. The forced simplification of Muslim names—stripped of familial, tribal and spiritual meaning—appears at first as administrative routine, but Brower re- veals it as identity erasure. The histo- rian contends that colonization begins not with gunfire but the filing cabinet, showing how the archive wounds long after violence subsides, reshaping lives across generations.

拼接译文：

> 转向国家控制的机制，本杰明·克劳德·布劳尔关于阿尔及利亚“名称管理”的论文以其对帝国权力更隐秘机制的冷酷分析而脱颖而出。穆斯林名称的强制简化——剥夺了家庭、部落和精神意义——乍看之下似乎只是行政常规，但布劳尔揭示这实际上是身份的抹去。这位历史学家认为，殖民化的开始并非是枪火，而是文件柜，展示了档案如何在暴力平息后仍然造成伤害，重塑跨越几代人的生活。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “剥夺了家庭、部落和精神意义” is understandable but syntactically awkward; “家庭意义” is also less precise than the source’s “familial meaning.”

### Courier-en / chain-bb259157de175710158b83efc171f4c1cc3bd849f9e5f6bb5a32da3dc02b9749 / page

Source refs: p2#3 → p3#1

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> How Indigenous knowledge drives scientific discover y

拼接译文：

> 土著知识如何推动科学发现

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### Courier-en / chain-b9d3ae9ef10504164762b0f0f795d83b8c39ae51734775e60e2ef3ad80e22637 / column

Source refs: p4#9 → p4#10

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> These practices represent entire knowledge systems. They encode, preserve, and transmit understanding across generations. Today, Indigenous communities worldwide are defending their rights to protect such cultural heritage while actively making the case of traditional knowledge systems as parallel scientific frameworks. As Fijian researcher Salanieta Kitolelei noted at the 2025 Second Pacific Island Ocean Conference in Honiara, Solomon Islands: “It is the same thing — we just use a different language to talk about the same thing.”

拼接译文：

> 这些实践代表了完整的知识体系。它们编码、保存并传递跨代的理解。今天，土著社区在全球范围内捍卫其保护这种文化遗产的权利，同时积极主张传统知识体系作为平行的科学框架。正如斐济研究员萨拉尼塔·基托雷利在2025年所罗门群岛霍尼亚拉举行的第二届太平洋岛屿海洋会议上所指出的：“这都是一样的事情——我们只是用不同的语言来谈论同样的事情。”

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “传递跨代的理解” is understandable but mildly unnatural in Chinese; “将理解传递给后代” or similar would be more idiomatic.

### Courier-en / chain-4edcd9c0b6db258e2b89c0f08b68f783d2eb7175d8cd00527e39c85cd3d6f017 / column

Source refs: p4#11 → p4#12

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Traditional Indigenous knowledge has gained recognition in recent years, thanks notably to international instruments like the United Nations Declaration on the Rights of Indigenous Peoples — but it is nonetheless threatened by cultural and commercial appropriation.

拼接译文：

> 传统的土著知识近年来获得了认可，这在很大程度上得益于诸如《联合国土著人民权利宣言》等国际文书，但它仍然受到文化和商业挪用的威胁。

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### Courier-en / chain-08dfd19892f672418cfe178b1afd6904ba332acbafa924d494885dcd1a78369e / column

Source refs: p4#22 → p4#23

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Among other roles, the LINKS programme currently hosts the Indigenous and Local Knowledge Technical Support Unit of IPBES (the Intergovernmental Science- Policy Platform on Biodiversity and Ecosystems Services). In this role, it provides support and expert advice to help IPBES better include Indigenous and local knowledge in its assessments.

拼接译文：

> 在其他角色中，LINKS 计划目前主办土著和IPBES（政府间生物多样性和生态系统服务科学政策平台）的地方知识技术支持单位。在这个角色中，它提供支持和专家建议，以帮助IPBES更好地将土著和地方知识纳入其评估中。

打分：adequacy=2 / fluency=2 / coherence=2 / penalty=6

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The first sentence misattaches the IPBES parenthetical and makes IPBES appear to modify “地方知识”; the intended meaning is that the unit for Indigenous and Local Knowledge belongs to IPBES. This also makes the sentence structure noticeably disrupted.
- fluency/style / minor: “在其他角色中” is understandable but unnatural in Chinese; “除其他职能外” or similar would be more idiomatic.

### Courier-en / chain-2094799736f4f390079e131da83f043e569d62fb85fe41ef6157afb43cdf3ebc / column

Source refs: p4#4 → p4#6 → p4#8

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> There are many more examples of how traditional knowledge has proven its worth, in areas as diverse as water management, agroforestry, health and fishing. Far more than a collection of techniques, these practices are also an expression of a worldview. Textile creation, for instance, has served as another form of navigation, this time in a spiritual sense. The woven skirts of Micronesia’s Outer Islands and the strip-weaving traditions of Ghana and Nigeria map community knowledge and cultural identity into symbolic pattern language.

拼接译文：

> 还有许多其他例子说明在各个领域证明了其价值，agroforestry、健康和渔业。这些实践远不止是一系列技术，它们也是一种世界观的表达。例如，纺织品的创造在精神层面上也作为另一种导航方式。密克罗尼西亚外岛的编织裙和加纳及尼日利亚的条纹编织传统将社区知识和文化身份映射为象征性的图案语言。

打分：adequacy=2 / fluency=2 / coherence=3 / penalty=5

Flags：omission=true / duplication=false / boundary_break=false

错误：

- accuracy/omission / major: The first sentence omits “traditional knowledge” as the subject and omits “water management”; “agroforestry” is left untranslated, and the resulting phrase “说明在各个领域证明了其价值” is grammatically incomplete.

### Courier-en / chain-2a195b6b201c13fa3be4edc23e3fa9e0bb165e4b7714ef116010f779917c1d1c / column

Source refs: p4#20 → p4#21

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> LINKS aims to build dialogue among Indigenous and local knowledge holders, natural and social scientists, resource managers and decision-makers to secure an active and equitable role for local communities in governance. The programme aims to strengthen knowledge transmission of elders’ knowledge, and to find a balance between community- based knowledge and global knowledge in formal science.

拼接译文：

> LINKS旨在促进土著和地方知识持有者之间的对话，自然和社会科学家、资源管理者以及决策者，以确保地方社区在治理中发挥积极和公平的作用。该项目旨在加强长者知识的传承，并在社区基础知识与正式科学的全球知识之间找到平衡。

打分：adequacy=3 / fluency=2 / coherence=3 / penalty=5

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The comma after “对话” leaves “自然和社会科学家、资源管理者以及决策者” insufficiently connected to the “among” relation, so the dialogue participants are not clearly coordinated as in the source.

### Courier-en / chain-7dc6fa7387ff19729850e8bef93e1749f2f675125c1ee407b351b1be39dcb3ec / column

Source refs: p5#5 → p5#3

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> On the Purus River, as the light fades and the heat lingers over the water, a pirarucu fish comes to the surface to gulp some air. This sound — deep, damp, ancestral — revives a pulse that this land had almost lost. “Nature was begging for our help,” recalls Chico Paumari, a young fisherman. “We would arrive at the lake to find there was nothing left. It was heartbreaking to see our food supply exhausted. We didn’t know how to feed our children.”

拼接译文：

> <style id='1'>在</style>普鲁斯河上，随着光线渐暗，热气在水面上徘徊，一条比拉鲁库鱼浮出水面，吞下一口空气。这声音——深沉、潮湿、古老——唤醒了这片土地几乎失去的脉动。“大自然在乞求我们的帮助，”年轻渔民奇科·保马里回忆道。“我们到达湖边时发现什么都没有了。它是看到我们的食物供应耗尽，令人心碎。我们不知道如何喂养我们的孩子。

打分：adequacy=3 / fluency=2 / coherence=4 / penalty=5

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/fluency / major: “它是看到我们的食物供应耗尽，令人心碎” incorrectly inserts “它是” and produces an ungrammatical rendering of “It was heartbreaking to see our food supply exhausted”; the intended meaning is still partly recoverable.

### Courier-en / chain-bd3b8f5e21564575d76a923e2a3ea7214473fd6637fc1e84e9f46ccd08a3d3ec / column

Source refs: p5#4 → p5#1

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Dawn gives off an odour of ferrous humidity mingled with brazier smoke. The Paumari, an Indigenous people of about two thousand souls living in the vast region of Amazonas state in the north-west of the country, have a way of defining themselves that can’t be found in any scientific textbook: “We are the people of the water, the only ones who truly live within it.” When the population of pirarucus, the world’s largest freshwater fish, fell to just 266 adult specimens in 2009, the Paumari faced an existential threat.

拼接译文：

> 黎明散发着铁质湿气与炉火烟雾交织的气味。保马里人是生活在该国西北部亚马逊州广阔地区的约两千人的土著民族，他们有一种自我定义的方式，这是无法找到的。在任何科学教科书中：“我们是水的人民，唯一真正生活在水中的人。”当世界上最大的淡水鱼——皮拉鲁库的数量在2009年降至仅266条成年个体时，保马里人面临着生存威胁。

打分：adequacy=2 / fluency=2 / coherence=2 / penalty=5

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The relative clause is incorrectly split into two sentences: “这是无法找到的。在任何科学教科书中” leaves the second sentence as a fragment and breaks the attachment of “in any scientific textbook” to the self-definition method.

### Courier-en / chain-b2c73d0ead297bfaf32caf70e05f5e2d5044849984352f96268aaf11af70ab6f / column

Source refs: p6#8 → p6#3

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> There are even quantum sensors that can read your thoughts. A special brain scanner that can be worn like a cycle helmet is so sensitive it can detect the electrical firing of individual neurons inside a patient’s brain, enabling researchers to “see” brain processes in real time. This device is already proving useful in analyzing a range of neurological disorders such as autism, epilepsy, dementia, and schizophrenia and is far less intrusive than other established imaging techniques like functional MRI where the patient has to lie very still for a lengthy period inside a noisy, claustrophobic machine.

拼接译文：

> 甚至有量子传感器可以读取你的思想。一种可以像骑行头盔一样佩戴的特殊脑扫描仪，其灵敏度如此之高，以至于能够检测到患者大脑中单个神经元的电信号，从而使研究人员能够实时“看到”大脑过程。该设备在分析一系列神经系统疾病方面已经证明是有用的，例如自闭症、癫痫、痴呆和精神分裂症，并且比其他已建立的成像技术（如功能性磁共振成像）更不具侵入性，后者要求患者必须躺得非常仍然在一台嘈杂、封闭的机器里待了很长时间。

打分：adequacy=3 / fluency=2 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/fluency / minor: The final clause “要求患者必须躺得非常仍然……待了很长时间” is grammatically awkward: “仍然” does not correctly express lying very still, and the tense/aspect of “待了” is mismatched. The intended meaning remains recoverable.

### Courier-en / chain-d21292f34c5f76002141470ce06de542343e85cf22456f65854c1a7b5beab10b / column

Source refs: p6#10 → p6#5

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> This quantum entanglement is far from being a novel phenomenon that only happens rarely in nature, nor is it restricted to a “spooky” telepathic connection between two separated particles. Rather, it is one of the most, if not <style id='1'>the</style> most, prevalent process in the entire Universe. Everything everywhere down in the quantum realm is constantly getting entangled and unentangled with everything else, all the time. The new quantum revolution, which involves technologies that make direct use of quantum superposition and entanglement, is already well underway and will without doubt transform our world.

拼接译文：

> 这种量子纠缠远非自然界中偶尔发生的新现象，也不仅限于两个分离粒子之间的“神秘”心灵感应连接。相反，它是整个宇宙中最普遍的过程之一，如果不是<style id='1'>最</style>普遍的话。无论何时何地，在量子领域中，始终与其他一切事物不断纠缠和解纠缠。新的量子革命，涉及直接利用量子叠加和纠缠的技术，已经在进行中，并将无疑改变我们的世界。

打分：adequacy=3 / fluency=3 / coherence=3 / penalty=5

Flags：omission=true / duplication=false / boundary_break=false

错误：

- accuracy/omission / major: The subject “Everything everywhere down in the quantum realm” is omitted, leaving “在量子领域中，始终与其他一切事物不断纠缠和解纠缠” without an explicit subject and weakening the universal claim.

### Courier-en / chain-f437e8c32f8a034f0d3b2771bc25f8c7dd4ad804435735c25d936a546c76d099 / page

Source refs: p7#4 → p8#8

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Not all commercial use of Indigenous knowledge linked to genetic resources constitutes biopiracy; some projects are mutually beneficial. For instance, the Indjalandji-Dhidhanu people in Australia have worked with researchers at the University of Queensland to build upon their Indigenous knowledge of spinifex, a hardy perennial tussock grass tradition- ally used for a variety of purposes. The collaborative research agreement includes provisions for benefit sharing. A spinoff company is now developing medical gels from cellulose nanofibers extracted from spinifex, and a composite material from the grass has been patented. Benefits that have already been shared under the agreement include employment opportunities for First Nations youth and funding for training and educational opportunities for Indigenous Australians.

拼接译文：

> 并非所有与遗传资源相关的土著知识的商业使用都构成生物盗窃；一些项目是互利的。例如，澳大利亚的Indjalandji-Dhidhanu人民与昆士兰大学的研究人员合作，基于他们对spinifex（一种耐旱的多年生丛生草，传统上用于多种用途）的土著知识进行研究。该合作研究协议包括利益分享的条款。现在，一家衍生公司正在开发从spinifex提取的纤维素纳米纤维制成的医疗凝胶，以及一种复合材料。草已经获得专利。根据协议已经共享的好处包括为第一民族青年提供的就业机会以及为土著澳大利亚人提供的培训和教育机会的资金。

打分：adequacy=2 / fluency=3 / coherence=2 / penalty=6

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The source says that a composite material made from the grass was patented, but the translation separates this into “以及一种复合材料。草已经获得专利,” making the grass rather than the composite material the patent object and incorrectly breaking the connected sentence.
- accuracy / minor: “hardy” is rendered as “耐旱” (drought-resistant), which narrows or changes the description of the grass.

### Courier-en / chain-04ed20197273619151b4bbaf98a6e6b9d467e331b634a1bed2355ebc01bada18 / column

Source refs: p8#12 → p8#4

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> For most of human history, interna- tion al law treated such biological resources as the “common heritage of humankind”, meaning that anyone could obtain and use them without needing to obtain permission or to share benefits with resource providers. However, with new developments in the science of genetics starting in the mid-twentieth century, products based on or derived from biodiversity came to be understood as “genetic resources”. This corresponded with new ways of assigning value to the components of biodiversity based on potential, rather than only actual uses.

拼接译文：

> 在人类历史的大部分时间里，国际法将这些生物资源视为“人类的共同遗产”，这意味着任何人都可以获取和使用这些资源，而无需获得许可或分享利益。与资源提供者的关系。然而，随着二十世纪中叶遗传学科学的新发展，基于生物多样性或源自生物多样性的产品被理解为“遗传资源”。这与基于潜在价值而非仅仅是实际用途的新方式相对应。

打分：adequacy=2 / fluency=2 / coherence=2 / penalty=11

Flags：omission=true / duplication=false / boundary_break=true

错误：

- seam/attachment / major: “分享利益。与资源提供者的关系” incorrectly inserts a sentence boundary and leaves “与资源提供者的关系” as a fragment, failing to express that benefits must be shared with resource providers.
- accuracy/omission / major: The final sentence omits the components of biodiversity as the objects whose value is being assigned, and weakens “new ways of assigning value” into merely “new ways ... corresponding.”
- fluency/style / minor: “遗传学科学的新发展” is a slightly awkward rendering of “new developments in the science of genetics.”

### Courier-en / chain-2e23feadc924099b9aa1920421ddf3a98f1e51996f91b9291555a23e4f4f5530 / column

Source refs: p8#7 → p8#1

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> The reinforced international framework of rules and agreements, built over the past 30 years, has brought about some positive change. Today, many countries require prospective users of Indigenous knowledge to first secure clear consent from the knowledge holders and sign agreements detailing how benefits will be shared.

拼接译文：

> 过去30年建立的强化国际规则和协议框架带来了积极的变化。今天，许多国家要求潜在的土著知识用户首先获得知识持有者的明确同意，并签署详细说明如何分享利益的协议。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “过去30年建立的强化国际规则和协议框架” is understandable but mildly awkward; the modifier order makes “强化” less natural than phrasing the framework as having been strengthened over the past 30 years.

### Courier-zh / chain-bb259157de175710158b83efc171f4c1cc3bd849f9e5f6bb5a32da3dc02b9749 / page

Source refs: p2#3 → p3#1

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 时代变迁背景下的土著知识

拼接译文：

> In the context of changing times <style id='1'>3 </style>Indigenous knowledge in the context of changing times {v3}

打分：adequacy=2 / fluency=1 / coherence=2 / penalty=10

Flags：omission=false / duplication=true / boundary_break=false

错误：

- duplication/artifact / major: The meaning is repeated: “In the context of changing times” is followed by the complete translation of the same source phrase, with the stray “3” and “{v3}” markup also left in the output.
- fluency/style / major: The duplicated wording and visible markup make the English output clearly unnatural and difficult to read as a clean title or phrase.

### Courier-zh / chain-7716fe0cbd8126d668825a53fed8baeb311f2ce47f6e633448824c4a3ede63d9 / column

Source refs: p4#7 → p4#14

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 这些实践代表着完整的知识体系。 它们将认知进行编码、加以保存并代代 相传。如今,世界各地的土著社区正 在捍卫保护此类文化遗产的权利,同 时积极阐明传统知识体系作为平行科土著人民积累的技艺与智慧并非只 是简单地代代相传,而是被系统化地编 纂成复杂的知识体系,太平洋与非洲的 纺织技艺便是有力例证。太平洋地区的 织工深谙植物生态学、帆船动力学及文 化礼仪规范,西非织工则精通织机技术、 天然染料与符号图案语言。在这两个地 区,知识通过学徒制与文化实践传承延 续。纺织品本身成为承载知识的“活档

拼接译文：

> These practices represent a complete system of knowledge. They encode, preserve, and pass down cognition through generations. Today, indigenous communities around the world are defending their rights to protect such cultural heritage while actively clarifying the value of traditional knowledge systems as parallel scientific frameworks. The skills and wisdom accumulated by indigenous peoples are not merely passed down through generations; they are systematically compiled into complex knowledge systems, with the textile techniques of the Pacific and Africa serving as powerful examples. Weavers in the Pacific are well-versed in plant ecology, sailing dynamics, and cultural etiquette, while West African weavers excel in loom technology, natural dyes, and symbolic pattern languages. In these two regions, knowledge is transmitted through apprenticeship and cultural practices. Textiles themselves become 'living archives' that carry knowledge.

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=2

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “pass down cognition through generations” is understandable but “传承知识/knowledge” would be more natural and semantically precise than “cognition.”
- accuracy/addition / minor: “clarifying the value of traditional knowledge systems” adds “the value,” which is not explicitly stated in the source; the source more directly says they are being presented or articulated as parallel scientific frameworks.

### Courier-zh / chain-2a195b6b201c13fa3be4edc23e3fa9e0bb165e4b7714ef116010f779917c1d1c / column

Source refs: p4#20 → p4#21

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 该计划旨在促进土著和地方知识掌握者、自然和社会科学家、 资 源 管 理 者 和 决 策 者 进 行 对 话, 确保地方社区在治理领域发挥积 极且公平的作用;同时着力于加强 长者知识传承,并在正规科学体 系中寻求社区本土知识与全球知 识之间的平衡。

拼接译文：

> The plan aims to promote indigenous and local At the same time, it focuses on strengthening the transmission of elder knowledge and seeks to balance community indigenous knowledge with global knowledge within the formal scientific system.

打分：adequacy=2 / fluency=1 / coherence=1 / penalty=5

Flags：omission=true / duplication=false / boundary_break=true

错误：

- seam/accuracy/omission / major: The first coordinated aim is truncated after “indigenous and local”: the dialogue among knowledge holders, scientists, resource managers, and decision-makers, and the goal of ensuring local communities’ active and equitable role in governance are missing. The fragment is then joined directly to “At the same time,” creating a severe seam discontinuity.

### Courier-zh / chain-7dc6fa7387ff19729850e8bef93e1749f2f675125c1ee407b351b1be39dcb3ec / column

Source refs: p5#5 → p5#3

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 在普鲁斯河上,暮光渐褪,热气仍在 水面萦绕,一条巨骨舌鱼浮出水面大 口吞吸着空气。这深沉、湿润、带着 古 老 气 息 的 声 响 唤 醒 了 这 片 土 地 几 近 断 绝 的 生 机。“ 大 自 然 在 向 我 们 求 救,”年轻渔民奇科·保马里 (Chico Paumari)回忆道,“我们赶到湖边时, 却发现空空如也。眼看生计没了着落,令人心碎,真不知道该怎么养活孩子。”

拼接译文：

> On the Purus River, twilight fades, and heat still lingers over the water's surface as a giant arapaima surfaces, gulping in air. This deep, humid sound, imbued with an ancient essence, awakens the nearly lifeless land. "Nature is calling for our help," recalls young fisherman Chico Paumari, "when we reached the lake, we found it completely empty. With our livelihoods in jeopardy, It's heartbreaking; I really don't know how to support my children.

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/fluency / minor: The translation slightly shifts “几近断绝的生机” from the land’s nearly extinguished vitality to the land itself being “nearly lifeless,” and the mid-quotation punctuation/capitalization around “when” and “It's” is mildly awkward.

### Courier-zh / chain-e6d0216792c96b8e3784898c236dd4e2c9302916bd6dd7b4cec3c418e56cbb87 / page

Source refs: p5#2 → p6#11

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 长久以来,学术研究与传统知识 各行其道,互不交融。技术人员运用 科学方法,土著社区则依赖直觉感知。 转 折 点 出 现 在 双 方 决 定“ 同 舟 共 济 ” 之时 —这一联盟由巴西最古老的原为纪念量子力学诞生 100 周年,联合国宣布将 2025 年定为国际量子科学技术年。 作为该倡议的牵头机构,联合国教科文组织于 2 月 4 日和 5 日在巴黎启动了这项为 期一年的活动,共吸引了1200 多名参与者,其中包括多位诺贝尔奖得主。

拼接译文：

> For a long time, academic research and traditional knowledge have followed their own paths, without merging. Technicians apply scientific methods, while indigenous communities rely on intuitive perception. The turning point occurs when both sides decide to 'row together' — this alliance is formed by Brazil's oldest indigenous people. To commemorate the 100th anniversary of the birth of quantum mechanics, the United Nations has declared 2025 as the International Year of Quantum Science and Technology. As the leading agency for this initiative, UNESCO launched this year-long event in Paris on February 4 and 5, attracting over 1,200 participants, including several Nobel Prize winners.

打分：adequacy=2 / fluency=4 / coherence=2 / penalty=5

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The source is cut or corrupted at “这一联盟由巴西最古老的原为纪念…”. The translation silently completes “原” as “indigenous people” and inserts a sentence boundary before “To commemorate…”, creating an unsupported completion and seam.

### Courier-zh / chain-bd3b8f5e21564575d76a923e2a3ea7214473fd6637fc1e84e9f46ccd08a3d3ec / column

Source refs: p5#4 → p5#1

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 黎 明 时 分, 空 气 里 弥 漫 着 铁 锈 般的潮湿气息,与炭火烟味交织在一 起。保马里人是一个约有两千人的土 著族群,世居在巴西西北部亚马孙州 的 广 袤 土 地 上。 他 们 对 自 己 的 定 义, 在 科 学 教 科 书 里 无 从 寻 觅:“ 我 们 是 水之民族,是唯一真正生活在水中的民族。”2009 年,世界上最大的淡水 鱼 — 巨骨舌鱼只剩下 266 尾成鱼, 保马里人的生存遭到威胁。

拼接译文：

> At dawn, the air is filled with a rust-like dampness, intertwined with the smell of charcoal smoke. The Paumari people are an indigenous group of about two thousand individuals, residing in the vast lands of the Amazon state in northwestern Brazil. Their self-definition cannot be found in scientific textbooks: "We are a people of the water, the only ones who truly live in the water. In 2009, the world's largest freshwater fish—the Arapaima—had only 266 adult individuals left, threatening the survival of the BaMara people.

打分：adequacy=2 / fluency=2 / coherence=2 / penalty=10

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The closing quotation mark after “We are a people of the water, the only ones who truly live in the water” is missing, so the 2009 sentence is incorrectly absorbed into the quotation.
- accuracy/name / major: The source refers to the Paumari people, but the translation changes the group name to “BaMara people” in the final sentence.

### Courier-zh / chain-300805450f245c38d6cecdd52a35704ab4acb6aad6a3902ca7814cb0f0962f2e / column

Source refs: p6#8 → p6#5

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 恰恰相反,即便不能称其为“无处不 在”,量子纠缠也是整个宇宙中最为普 遍的现象。在量子领域里,一切事物 时时刻刻都在不断地与其他事物发生 纠缠与解纠缠,从未停息。新的量子 革命涉及直接利用量子叠加与纠缠的其 中 一 项 技 术 便 是 量 子 传 感。 如 今, 我们已拥有量子传感设备,能够感知 地球重力变化中十亿分之一的微小差 异,这类设备不仅有助于研究地球气 候, 在 建 筑 行 业 也 有 诸 多 实 际 应 用。 甚至还有正在研发的量子传感器,用 于探寻暗物质 —这种神秘莫测的隐 形物质维系着星系的完整。

拼接译文：

> On the contrary, even if it cannot be called "ubiquitous," quantum entanglement is the most prevalent phenomenon in the entire universe. In the quantum realm, everything is constantly entangled and disentangled with other things, never ceasing. The new quantum revolution involves directly utilizing quantum superposition and entanglement. One of the technologies is quantum sensing. Today, we have quantum sensing devices that can detect minute differences in Earth's gravitational changes down to one billionth. These devices not only aid in studying Earth's climate but also have numerous practical applications in the construction industry. There are even quantum sensors under development aimed at exploring dark matter — this mysterious, invisible substance that maintains the integrity of galaxies.

打分：adequacy=3 / fluency=3 / coherence=2 / penalty=5

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The source presents quantum sensing as one of the technologies in the new quantum revolution that directly uses quantum superposition and entanglement, but the translation splits this into two sentences, weakening the grammatical and logical attachment between the two clauses.

### Courier-zh / chain-c6db3e8d4d3c2cb49d131dc9a918e447a124746e565bb83b9cc3a23be9817775 / column

Source refs: p6#7 → p6#3

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 量子传感器在医学领域的另一项 令 人 振 奋 的 应 用 是“ 纠 缠 相 机 ”, 目 前正被用于乳腺癌组织样本成像。其 背后的科学原理听起来简直如同魔法。 这种技术依赖两种光的量子纠缠:一种是红外光,它非常适合生物成像,能 够轻松穿透组织内部;另一种是可见 光,它无法穿透组织,但能在相机中 生成更清晰的图像。这项技术能为我 们提供红外光探测过的组织样本的相 关信息。纠缠相机能够为肿瘤科医生 提供指导,快速判断女性在乳腺癌手 术后是否应接受化疗。

拼接译文：

> Another exciting application of quantum sensors in the medical field is the "entangled photon source," which is currently being used for imaging breast cancer tissue samples. The scientific principles behind it sound almost like magic. This technology relies on the quantum entanglement of two types of light: one One type is infrared light, which is very suitable for biological imaging and can easily penetrate tissues; the other is visible light, which cannot penetrate tissues but can generate clearer images in cameras. This technology provides us with relevant information about tissue samples detected by infrared light. The entangled camera can guide oncologists in quickly determining whether women should undergo chemotherapy after breast cancer surgery.

打分：adequacy=2 / fluency=3 / coherence=3 / penalty=6

Flags：omission=false / duplication=true / boundary_break=false

错误：

- accuracy/consistency / major: “纠缠相机” is mistranslated as “entangled photon source” in the first sentence; this names a different device and conflicts with the later “entangled camera.”
- duplication/fluency / minor: “one One type” unnecessarily repeats “one.”

### Courier-zh / chain-3ffb19d62f1b0abd5a9c01c092276bd413f6e9e57eb0e01d9f3908ce252c68fa / column

Source refs: p7#12 → p7#5

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 然 而, 生 物 探 索 也 因“ 搭 便 车 ” 受到了批评,被指责无偿利用了土著 人民和其他当地族群的知识成果。当 土著知识在科学调研、产品开发或商业化过程中未能获得充分认可,且知 识使用者未与祖传知识持有者合理分 享惠益时,这种行为便可被称为“生 物剽窃”。

拼接译文：

> However, biological exploration has also faced criticism for "free-riding," being accused of unethically exploiting the knowledge and成果 of indigenous peoples and other local groups. When indigenous knowledge is used in scientific research, product development, or commerce, When the commercialization process fails to obtain adequate recognition, and the knowledge users do not reasonably share benefits with the holders of ancestral knowledge, such behavior can be referred to as 'biopiracy.'

打分：adequacy=2 / fluency=2 / coherence=2 / penalty=10

Flags：omission=false / duplication=true / boundary_break=true

错误：

- accuracy/omission / major: The phrase “knowledge and成果” leaves the Chinese word 成果 untranslated, creating a visible mixed-language segment.
- seam/attachment / major: The repeated “When” creates a malformed attachment: “When indigenous knowledge is used ... commerce” is left hanging, while the following clause incorrectly makes “the commercialization process” the subject that fails to obtain recognition. The source instead refers to indigenous knowledge not receiving recognition during scientific research, product development, or commercialization.

### Courier-zh / chain-f437e8c32f8a034f0d3b2771bc25f8c7dd4ad804435735c25d936a546c76d099 / page

Source refs: p7#4 → p8#8

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 并非所有与遗传 资源相关的土 著知识商业化利用行为都构成生物剽 窃;部分项目实现了互利共赢。以澳大 利亚的印贾兰吉 - 迪达努 (Indjalan- dji-Dhidhanu) 部族为例,该部族与 昆士兰大学的研究人员合作,根据其 关于三齿稃 (一种多年生丛生草本植 物,传统用途广泛) 的土著知识开展 研究。双方签订的合作研究协议中包含惠益分享条款。一家衍生企业目前 正利用从三齿稃中提取的纤维素纳米 纤维开发医用凝胶,同时,该草本植 物制成的复合材料也已获得专利。根 据该协议,已实现的惠益分享包括为 第一民族青年提供就业机会,并为澳 大利亚土著群体提供培训与教育相关 的资金支持。

拼接译文：

> Not all commercial uses of indigenous knowledge related to genetic resources constitute biopiracy; some projects have achieved mutually beneficial outcomes. Taking the Indjalan-dji-Dhidhanu tribe in Australia as an example, this tribe collaborated with researchers from the University of Queensland to conduct research based on their indigenous knowledge regarding the three-toothed grass (a perennial herbaceous plant with extensive traditional uses). The cooperation research agreement signed by both parties includes A derivative company is currently developing medical gels using cellulose nanofibers extracted from three-pronged bristles, and the composite materials made from this herb have also been patented. According to the agreement, the realized benefit-sharing includes providing employment opportunities for First Nations youth and funding support for training and education for Australian Indigenous communities.

打分：adequacy=2 / fluency=2 / coherence=2 / penalty=7

Flags：omission=true / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The sentence stating that the cooperation agreement contains benefit-sharing provisions is incorrectly cut after “includes,” and the following sentence is attached as its object: “includes A derivative company...”. This omits the benefit-sharing clauses and creates a major seam/attachment error.
- accuracy/terminology / minor: The same plant name is rendered inconsistently as “three-toothed grass” and “three-pronged bristles,” making the referent and terminology less accurate.
- fluency/style / minor: “The cooperation research agreement” and “the realized benefit-sharing includes” are understandable but unnatural English formulations.

### Courier-zh / chain-5e580a82aedb412d7d1a025650b16f4a307fda12edc0a4d1ab9d88a74a1765b0 / column

Source refs: p7#8 → p7#3

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 由摩洛哥阿甘树 (学名:Argania spinosa L.) 坚果提取的油脂则是又 一例证。如今,阿甘油被广泛应用于 全球各类护发和护肤产品中,其用途 本质上与阿马齐格 (又称柏柏尔) 妇 女 沿用了 一 千多 年的 用 途如出 一 辙。 虽然部分持有相关专利并销售阿甘油 相关产品的国际巨头已与阿马齐格妇 女合作社签订了惠益分享协议,但其 他企业似乎从未与阿马齐格社群共享 过相关惠益。

拼接译文：

> From the Moroccan argan tree (scientific name: Argania The oil extracted from the nuts of Argania spinosa L.) is another example. Today, argan oil is widely used in various hair and skin care products around the world, and its uses are essentially the same as those that the Amazigh (also known as Berber) women have relied on for over a thousand years. Although some international giants holding relevant patents and selling argan oil products have signed benefit-sharing agreements with the Amazigh women's cooperatives, other companies seem to have never shared any related benefits with the Amazigh community.

打分：adequacy=2 / fluency=2 / coherence=2 / penalty=5

Flags：omission=false / duplication=true / boundary_break=true

错误：

- seam/attachment / major: The first sentence is malformed: “Argania” is stranded before “The oil extracted,” while the scientific name is repeated and completed later as “Argania spinosa L.” This misattaches the parenthetical and disrupts the source sentence structure, although the intended meaning is partly recoverable.

### Courier-zh / chain-2e23feadc924099b9aa1920421ddf3a98f1e51996f91b9291555a23e4f4f5530 / column

Source refs: p8#7 → p8#1

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 历经 30 年构建的强化版国际规则与 协议框架已带来积极变化。如今,许 多国家要求,土著知识的潜在使用者必 须 首 先 获 得 知 识 持 有 者 的 明 确 同 意,并签署详细载明惠益分享方式的 协议。

拼接译文：

> The enhanced international rules and agreement framework built over 30 years has brought about positive changes. Today, many countries are requesting the inclusion of benefit-sharing clauses for potential users of indigenous knowledge. It is essential to first obtain the explicit consent of the knowledge holders and sign an agreement that clearly outlines the benefit-sharing methods.

打分：adequacy=2 / fluency=4 / coherence=3 / penalty=5

Flags：omission=false / duplication=false / boundary_break=true

错误：

- accuracy/attachment / major: The source says that many countries require potential users of indigenous knowledge to first obtain the knowledge holders' explicit consent and sign an agreement specifying benefit sharing. The translation instead says countries are requesting the inclusion of benefit-sharing clauses, shifting the required actions and their subject from potential users obtaining consent and signing an agreement to countries requesting clauses.

### Courier-zh / chain-04ed20197273619151b4bbaf98a6e6b9d467e331b634a1bed2355ebc01bada18 / column

Source refs: p8#12 → p8#4

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 在人类历史的大部分时期,国际 法都将这类生物资源视为“人类共有 遗产”,这意味着任何人都可获取并使用这些资源,无需获得资源提供者 的许可,也不必与其分享惠益。然而, 自 20 世纪中叶遗传学取得新进展以 来,基于生物多样性或由其衍生的相 关产品开始被视为“遗传资源”。这恰 好与生物多样性价值评估方式的革新 同步 —其价值不再仅取决于实际用 途,更延伸至潜在应用。

拼接译文：

> For most of human history, international law has regarded these biological resources as "the common heritage of mankind," meaning that anyone can access and Using these resources, there is no need to obtain permission from the resource provider, nor is it necessary to share benefits with them. However, since the mid-20th century, with new advances in genetics, products based on biodiversity or derived from it have begun to be regarded as "genetic resources." This coincides with the innovation in the valuation of biodiversity — its value is no longer solely dependent on actual use, but extends to potential applications.

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=2

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “access and Using” has an unnecessary capitalization, and “meaning that anyone can access and Using these resources, there is no need...” is grammatically awkward because the construction shifts from the subject “anyone” to the dummy subject “there.”
- fluency/style / minor: “the innovation in the valuation of biodiversity” is understandable but unnatural and slightly less precise than “innovations in how biodiversity is valued.”

### FD-en-v2 / chain-b91d9aaaac7b915d5bea39be2764dca9d5f576f8127f0f8bd8dd7cbf1593311d / column

Source refs: p6#6 → p6#7

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Speaking ahead of the IMF’s spring meetings in April, Georgieva said the con- flict had cut global oil and gas flows, driv- ing up energy prices and disrupting sup-ply chains. “A resilient world economy is being tested again by the war in the Mid- dle East,” she said. She warned that there would be “no neat and clean return” to the prewar situation.

拼接译文：

> 在四月国际货币基金组织春季会议前，格奥尔基耶娃表示，冲突切断了全球的石油和天然气流动，推高了能源价格并扰乱了供给链。她说：“中东战争再次考验着一个韧性的世界经济。”她警告说，无法“整洁而干净地回到”战前的局面。

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=2

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “一个韧性的世界经济” is understandable but unnatural; “具有韧性的世界经济” would better express “a resilient world economy.”
- accuracy/fluency / minor: “无法‘整洁而干净地回到’战前的局面” is a literal and awkward rendering of “there would be ‘no neat and clean return’,” with a slight shift from “there would be no return” to “it would be impossible to return.”

### FD-en-v2 / chain-9d60894dc6a4bee26149b84f9a068833bfa3f8238b318a733ea6d051bcb93832 / column

Source refs: p6#9 → p6#12

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> As well as war-hit countries in the Per- sian Gulf, Georgieva said that sub-Saharan Africa and small island states were among the most exposed, citing heavy reliance on fuel imports and rising food and fertilizer costs that are worsening poverty and food insecurity. Island econo- mies at the end of global shipping routes also face heightened risks of fuel shortages, she said.

拼接译文：

> 乔治耶娃表示，除了波斯湾的战争受害国，撒哈拉以南非洲和小岛屿国家也是最脆弱的，原因是对燃料进口的高度依赖以及不断上涨的食品和肥料成本。这些成本正在加剧贫困和食品不安全。她说，位于全球航运路线末端的岛屿经济体也面临着燃料短缺的更大风险。

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### FD-en-v2 / chain-1a3e54fe322e416620c71a2d924d95aadf11bc690d0ea542d6b5ae3964fdc854 / column

Source refs: p9#18 → p9#20

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> Switzerland replaces its banknotes every 15–20 years. The forthcoming series—the bank’s 10th—preserves another Swiss peculiarity, the 1,000 franc bill (about $1,250), the world’s larg- est denomination in active circulation.

拼接译文：

> 瑞士每15到20年更换一次纸币。即将推出的系列——该银行的第十个——保留了另一个瑞士特性，即1,000法郎纸币（约1,250美元），这是世界上流通中最大的面额。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “该银行的第十个”在中文中略显悬空，宜明确为“该银行发行的第十套（纸币）系列”；“流通中最大的面额”也稍显生硬。

### ITU-zh / chain-197c96fd45bfa933e3ebfef82333ae807e5d9e3306fc9cd719de18e20048d152 / column

Source refs: p7#4 → p7#5

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> “世界无线电通信大会的复杂性日益增加,其 原因在于,大量无线电通信服务需要为新的应用而使用频谱和轨道资源;在于研究组可 用于开展共用和兼容性研究的时间有限;而 且在于每个成员国的需求不同”,赵表示。

拼接译文：

> The complexity of the World Radiocommunication Conference is increasing, due to the fact that a large number of radiocommunication services need to use spectrum and orbital resources for new applications; this is also because the time available for study groups to conduct shared and compatibility research is limited; and because the needs of each member state are different,” Zhao stated.

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/accuracy / minor: “shared and compatibility research” is awkward and slightly misrenders “共用和兼容性研究,” which means research on sharing and compatibility.

### WIPO-zh / chain-94f066e6e393e182ddd342f5ac2b500e910c10a2750a178115d2768073b6d865 / page

Source refs: p2#9 → p3#5

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 同大多数艺术家一样,他60%的收入来自演出, 而流媒体收入只占15%。他还与多个品牌合作,在观众中推广它们的产品。通过这段 经历,他了解到知识产权的另一面。

拼接译文：

> Like most artists, 60% of his income comes from performances, while streaming revenue accounts for only 15%. He also collaborates with several brands. Promoting their products among the audience. Through this experience, he learned about another aspect of intellectual property.

打分：adequacy=3 / fluency=2 / coherence=2 / penalty=5

Flags：omission=false / duplication=false / boundary_break=true

错误：

- seam/attachment / major: The Chinese sentence links the brand collaboration with the participial modifier meaning “promoting their products,” but the translation incorrectly breaks this into a fragment: “He also collaborates with several brands. Promoting their products among the audience.”

### WIPO-zh / chain-be1f3a3da24baa49b26d5b37bda40919d32af8dcbbdb0ac1e6181149b2be1226 / column

Source refs: p2#4 → p2#5

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 同年,V'ghn被提名为格林纳达、卡里亚库岛和小 马提尼克岛的文化大使,以表彰他年纪轻轻就为 格林纳达音乐事业做出的贡献。2025年4月,他成为世界知识产权组织(产权组织)新的知识产权 青年大使。

拼接译文：

> In the same year, V'ghn was nominated as the cultural ambassador for Grenada, Carriacou, and Petite Martinique, in recognition of his contributions to Grenada's music industry at such a young age. In April 2025, he became the new youth ambassador for the World Intellectual Property Organization (WIPO).

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### bull-zh / chain-db99e3f0b8af51486ffcc6a567182de88654146aefa9991358255cae2795ee26 / column

Source refs: p3#4 → p3#8

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 强大的国家核安保制度需要受过 良好训练和教育的专业人员。参加意原子能机构的“事件和贩卖数据 库”记录丢失或被盗的材料,从而减 少材料落入坏人手中的风险,并提高 材料被追回的机会(第24页)。如辐射 探测背包等创新技术(第22页)在探 测可能被用于恶意目的的材料方面发 挥着关键作用。

拼接译文：

> A strong national nuclear security system requires well-trained and educated professionals. Participating in the The IAEA's 'Incident and Trafficking Database' records materials that are lost or stolen, thereby reducing the risk of materials falling into the wrong hands and increasing the chances of recovery (page 24). Innovative technologies, such as radiation detection backpacks (page 22), play a key role in detecting materials that may be used for malicious purposes.

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=true / boundary_break=false

错误：

- fluency/style / minor: “the The IAEA's” unnecessarily repeats the article “the,” creating a minor grammatical and fluency error.

### bull-zh / chain-7c5f771e9396f9e9b266a707c314e81f2539fba7852a5dd1918151739af2e4f0 / page

Source refs: p6#15 → p7#14

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 各国利用这些系统和措施来防止、探知和应对核材料或其他放射性物质的恶 意使用的威胁。它们涵盖的范围从立法和法规到威胁和风险评估,从实物保护到核安保文化。这些系统和措施是一个国家的国家核安保制度的重要组成 部分,在确保和平利用核科学技术的可持续性方面发挥着重要作用。

拼接译文：

> Countries utilize these systems and measures to prevent, detect, and respond to the threat of malicious use of nuclear materials or other radioactive substances. They cover a range from legislation and regulations to threat and risk assessments, from physical protection to nuclear security culture. These systems and measures are an important component of a country's national nuclear security regime, playing a crucial role in ensuring the sustainability of the peaceful use of nuclear science and technology.

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### bull-zh / chain-a3398704152e142e7a1f5f9156b82fd41ace1f3572a07e913ced7494e5977a0b / page

Source refs: p8#8 → p9#0

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> “‘核安保综合支助计划’的价值 得到了许多国家的认可,无论它们只 是刚刚起步建立适当的核安保立法框 架,还是已经运行核电厂几十年。” 国际原子能机构核安保官员Zéphirin Ouédraogo说。迄今为止,已有114 个 国家起草、定稿或批准了“核安保综 合支助计划”。其中,84个国家已正式 核准“核安保综合支助计划”并已将 其付诸实施。

拼接译文：

> The value of the 'Integrated Nuclear Security Support Plan' has been recognized by many countries, whether they are just beginning to establish appropriate nuclear security legislative frameworks or have been operating nuclear power plants for decades." - Zéphirin, IAEA nuclear security official Ouédraogo stated that to date, 114 countries have drafted, finalized, or approved the Integrated Nuclear Security Support Plan. Among them, 84 countries have officially endorsed the Integrated Nuclear Security Support Plan and have put it into practice.

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: The attribution “- Zéphirin, IAEA nuclear security official Ouédraogo stated” awkwardly inserts the job description between the person's given name and surname and uses a malformed quotation-to-attribution transition.

### bull-zh / chain-28452af1f71422e247b664fd6f60ff514e7d9ff5db2508b2b782d95eea229206 / column

Source refs: p8#3 → p8#7

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> “核安保综合支助计划”帮助一个 国家确定并优先考虑其核安保需求,并“核安保综合支助计划”是针对一 个国家的需求而量身定做的,无论是 涉及保护少量放射性物质还是与核电 计划有关的大量放射性物质。这些计 划帮助每个国家,无论其核安保制度 成熟与否。

拼接译文：

> The "Integrated Nuclear Security Support Plan" helps a country identify and prioritize its nuclear security needs, and The "Integrated Nuclear Security Support Plan" is tailored to the needs of a country, whether it involves the protection of small amounts of radioactive material or large quantities related to nuclear power programs. These plans assist each country, regardless of the maturity of its nuclear security system.

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: The capitalization in “and The” is awkward within the sentence, and repeating the full plan title after “and” makes the coordination mildly clumsy, though the meaning remains clear.

### bull-zh / chain-300c072e1a7fda9ef8d8a142d2482c30348bacff4063c6a8306f0301a5baab61 / column

Source refs: p9#6 → p9#7

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 作 为 “ 核 安 保 综 合 支 助 计 划 ”定期审查和更新的一部分,塞内加尔 的“核安保综合支助计划”于2017年 进行了修订,以反映该国自该计划实 施以来取得的成就,并审查其核安保 优先事项和需求。计划于2020年进行 下一次修订。

拼接译文：

> As part of the Integrated Nuclear Security Support Plan As part of a regular review and update, Senegal's Integrated Nuclear Security Support Plan was revised in 2017 to reflect the achievements the country has made since the implementation of the plan and to review its nuclear security priorities and needs. The next revision is scheduled for 2020.

打分：adequacy=3 / fluency=2 / coherence=2 / penalty=5

Flags：omission=false / duplication=true / boundary_break=true

错误：

- seam/duplication / major: The translation begins with the incomplete and redundant phrase “As part of the Integrated Nuclear Security Support Plan” before repeating “As part of a regular review and update,” creating a broken sentence seam and unnecessary duplication.

### fd-zh / chain-8177231a444316d63a6efd53ad88295f156416676984e5791a760fe81b191073 / column

Source refs: p4#2 → p4#3

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 令人烦恼的事实是,在过去十年中, 尤其是在 2008—2009 年全球金融危机之后,劳动者平均产出和全要素生产力(用 于测量包括资本和劳动在内的总体生产力, 也反映了技术等因素的作用)已经急剧减 速。这种现象在发达经济体表现得非常明 显,而且似乎也延伸到了发展中国家(见图 1)。

拼接译文：

> The troubling fact is that, over the past decade, especially after the 2008-2009 global financial crisis, the average output of workers and total factor productivity (which measures overall productivity including capital and labor, and also reflects the impact of factors such as technology) has sharply slowed down. This phenomenon is particularly evident in developed economies and seems to have extended to developing countries as well (see Figure 1).

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### fd-zh / chain-da1e462ccbace9551ce6651f6fd7202e8d3feafc5f625a1805fa1030ea7af3a4 / column

Source refs: p5#6 → p5#7

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 与典型的经济减速不同,严重 萧条(通常伴随着金融危机)包括大 规模持久性的产出下降。这些产出损 失反映的不仅是就业和投资的持续 下降,还有生产力的持久下降(见图 2)。 而全球金融危机之后的情况与严重萧条毫无二致。

拼接译文：

> Unlike typical economic slowdowns, severe recessions (often accompanied by financial crises) involve large-scale and persistent declines in output. These output losses reflect not only a sustained decrease in employment and investment but also a lasting decline in productivity (see Figure 2). The situation after the global financial crisis is no different from that of severe recessions. The lines are identical.

打分：adequacy=2 / fluency=4 / coherence=3 / penalty=10

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/terminology / major: “严重萧条” means “severe depression,” but it is repeatedly translated as “severe recessions,” changing the key economic concept.
- accuracy/addition / major: “The lines are identical” has no corresponding information in the source and adds an unsupported claim.

### fd-zh / chain-95d57700e10103257abdfe8393675a32e74423a6fdbc2ca01bd9c3caff21af7c / column

Source refs: p5#3 → p5#8

Item status: `SCORED` / change: `CHANGED`


Prompt SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` / model: `gpt-5.6-luna`

原文：

> 一般来说,生产力增长来自于技术创新及扩散,对这 两方面或其中之一的减速原因并不缺乏解释,其中包括抱 怨衰退的信息和通信技术繁荣(Fernald,2015 ;Gordon, 2016);懒散的企业和不充分的劳动力和产品市场改革 (Andrews、Criscuolo 和 Gal,2015 ;Cette、Fernald 和 Mojon,2016);专业知识资本和赢家通吃市场动力学的兴但是,重大(但似乎短暂的)金融冲击怎么能对生产 力产生如此大规模持久性的效应呢?

拼接译文：

> Generally speaking, productivity growth comes from technological innovation and diffusion. There is no shortage of explanations for the slowdown in either or both of these aspects, including complaints about the decline in information and communication technology booms (Fernald, 2015; Gordon, 2016); sluggish firms and insufficient labor and product market reforms (Andrews, Criscuolo, and Gal, 2015; Cette, Fernald, and Mojon, 2016); the dynamics of knowledge capital and winner-takes-all markets. However, how can significant (but seemingly short-lived) financial shocks have such a large-scale and persistent effect on productivity?

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=2

Flags：omission=true / duplication=false / boundary_break=false

错误：

- accuracy/omission / minor: The source's final list item includes the rise/emergence of knowledge capital and winner-take-all market dynamics, but “the rise” is omitted in the translation.
- accuracy/fluency / minor: “the decline in information and communication technology booms” is awkward and slightly distorts the likely meaning of a declining information-and-communication-technology boom.
