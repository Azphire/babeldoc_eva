# T4 MQM v2 逐接缝明细

- prompt v2 SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f`
- selected model: `gpt-5.6-luna`
- model parameters: `{'max_completion_tokens': 1200, 'max_retries': 0, 'reasoning_effort': 'medium'}`
- chains (C): 17
- members (M): 35
- scoring coverage: 17/17
- baseline mapping coverage: 35/35

### Courier-en / chain-04ed20197273619151b4bbaf98a6e6b9d467e331b634a1bed2355ebc01bada18 / column

Source refs: p8#12 → p8#4

原文：

> For most of human history, interna- tion al law treated such biological resources as the “common heritage of humankind”, meaning that anyone could obtain and use them without needing to obtain permission or to share benefits with resource providers. However, with new developments in the science of genetics starting in the mid-twentieth century, products based on or derived from biodiversity came to be understood as “genetic resources”. This corresponded with new ways of assigning value to the components of biodiversity based on potential, rather than only actual uses.

拼接译文：

> 在人类历史的大部分时间里，国际法将这些生物资源视为“人类共同遗产”，这意味着任何人都可以在不需要获得许可或与资源提供者分享利益的情况下获取和使用它们。然而，随着二十世纪中叶基因科学的新发展，基于生物多样性或从中衍生的产品被理解为“遗传资源”。这与基于潜在价值而非仅仅是实际用途的新方式相对应，赋予了生物多样性成分新的价值。

打分：adequacy=3 / fluency=4 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/distortion / minor: “based on potential, rather than only actual uses” is rendered as “基于潜在价值而非仅仅是实际用途,” changing the contrast from potential versus actual uses to potential value versus actual uses. The added “赋予了生物多样性成分新的价值” also slightly overstates the source.

### Courier-en / chain-08dfd19892f672418cfe178b1afd6904ba332acbafa924d494885dcd1a78369e / column

Source refs: p4#22 → p4#23

原文：

> Among other roles, the LINKS programme currently hosts the Indigenous and Local Knowledge Technical Support Unit of IPBES (the Intergovernmental Science- Policy Platform on Biodiversity and Ecosystems Services). In this role, it provides support and expert advice to help IPBES better include Indigenous and local knowledge in its assessments.

拼接译文：

> 在其他角色中，LINKS计划目前承办国际政府间生物多样性和生态系统服务科学政策平台（IPBES）的土著和地方知识技术支持单位。在这个角色中，它提供支持和专家建议，以帮助IPBES更好地将土著和地方知识纳入其评估中。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “在其他角色中” and “承办……单位” are understandable but somewhat literal or awkward Chinese phrasing; “纳入其评估中” is also mildly redundant.

### Courier-en / chain-2094799736f4f390079e131da83f043e569d62fb85fe41ef6157afb43cdf3ebc / column

Source refs: p4#4 → p4#6 → p4#8

原文：

> There are many more examples of how traditional knowledge has proven its worth, in areas as diverse as water management, agroforestry, health and fishing. Far more than a collection of techniques, these practices are also an expression of a worldview. Textile creation, for instance, has served as another form of navigation, this time in a spiritual sense. The woven skirts of Micronesia’s Outer Islands and the strip-weaving traditions of Ghana and Nigeria map community knowledge and cultural identity into symbolic pattern language.

拼接译文：

> 传统知识在水管理、农林业、健康和渔业等多个领域证明了其价值的例子还有很多。这些实践不仅仅是一系列技术的集合，更是世界观的体现。例如，纺织品的创作在精神层面上也作为另一种导航方式。密克罗尼西亚外岛的编织裙子以及加纳和尼日利亚的条纹编织传统，将社区知识和文化认同映射成象征性的图案语言。

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=2

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/terminology / minor: “strip-weaving traditions” is rendered as “条纹编织传统,” which suggests striped weaving rather than the tradition of weaving narrow strips, causing a minor terminology distortion.
- fluency/style / minor: “一系列技术的集合” is somewhat redundant and less natural than a direct rendering of “a collection of techniques.”

### Courier-en / chain-2a195b6b201c13fa3be4edc23e3fa9e0bb165e4b7714ef116010f779917c1d1c / column

Source refs: p4#20 → p4#21

原文：

> LINKS aims to build dialogue among Indigenous and local knowledge holders, natural and social scientists, resource managers and decision-makers to secure an active and equitable role for local communities in governance. The programme aims to strengthen knowledge transmission of elders’ knowledge, and to find a balance between community- based knowledge and global knowledge in formal science.

拼接译文：

> LINKS旨在促进土著和地方知识持有者、自然和社会科学家、资源管理者以及决策者之间的对话，以确保地方社区在治理中发挥积极和公平的作用。该项目旨在加强长者知识的传承，并在社区基础知识与正式科学中的全球知识之间找到平衡。

打分：adequacy=3 / fluency=4 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/wording / minor: “社区基础知识”通常表示“basic knowledge in the community”，而不是“community-based knowledge”；应译为“以社区为基础的知识”或“社区知识”。

### Courier-en / chain-2e23feadc924099b9aa1920421ddf3a98f1e51996f91b9291555a23e4f4f5530 / column

Source refs: p8#7 → p8#1

原文：

> The reinforced international framework of rules and agreements, built over the past 30 years, has brought about some positive change. Today, many countries require prospective users of Indigenous knowledge to first secure clear consent from the knowledge holders and sign agreements detailing how benefits will be shared.

拼接译文：

> 过去30年建立的强化国际规则和协议框架带来了积极的变化。如今，许多国家要求潜在的土著知识使用者首先获得知识持有者的明确同意，并签署详细说明如何分享利益的协议。

打分：adequacy=3 / fluency=4 / coherence=4 / penalty=1

Flags：omission=true / duplication=false / boundary_break=false

错误：

- accuracy/omission / minor: “some positive change” is translated as “积极的变化,” omitting the quantifier “some” (一些).

### Courier-en / chain-4edcd9c0b6db258e2b89c0f08b68f783d2eb7175d8cd00527e39c85cd3d6f017 / column

Source refs: p4#11 → p4#12

原文：

> Traditional Indigenous knowledge has gained recognition in recent years, thanks notably to international instruments like the United Nations Declaration on the Rights of Indigenous Peoples — but it is nonetheless threatened by cultural and commercial appropriation.

拼接译文：

> 传统的土著知识近年来获得了认可，这在很大程度上得益于国际文书，如《联合国土著人民权利宣言》——但它仍然受到文化和商业挪用的威胁。

打分：adequacy=3 / fluency=4 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/nuance / minor: “thanks notably to” means notably due to these instruments, whereas “在很大程度上得益于” changes this to “to a large extent,” introducing a minor degree shift.

### Courier-en / chain-7dc6fa7387ff19729850e8bef93e1749f2f675125c1ee407b351b1be39dcb3ec / column

Source refs: p5#5 → p5#3

原文：

> On the Purus River, as the light fades and the heat lingers over the water, a pirarucu fish comes to the surface to gulp some air. This sound — deep, damp, ancestral — revives a pulse that this land had almost lost. “Nature was begging for our help,” recalls Chico Paumari, a young fisherman. “We would arrive at the lake to find there was nothing left. It was heartbreaking to see our food supply exhausted. We didn’t know how to feed our children.”

拼接译文：

> 在普鲁斯河上，随着光线逐渐消退，热气在水面上弥漫，一条皮拉鲁库鱼浮出水面，吞咽一些空气。这声音——深沉、潮湿、古老——唤醒了这片土地几乎失去的脉动。“大自然在乞求我们的帮助，”年轻渔民奇科·保马里回忆道。“我们到达湖边时发现什么都没有了。看到我们的食物供应耗尽，令人心碎。我们不知道如何养活我们的孩子。”

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### Courier-en / chain-b2c73d0ead297bfaf32caf70e05f5e2d5044849984352f96268aaf11af70ab6f / column

Source refs: p6#8 → p6#3

原文：

> There are even quantum sensors that can read your thoughts. A special brain scanner that can be worn like a cycle helmet is so sensitive it can detect the electrical firing of individual neurons inside a patient’s brain, enabling researchers to “see” brain processes in real time. This device is already proving useful in analyzing a range of neurological disorders such as autism, epilepsy, dementia, and schizophrenia and is far less intrusive than other established imaging techniques like functional MRI where the patient has to lie very still for a lengthy period inside a noisy, claustrophobic machine.

拼接译文：

> 甚至有量子传感器可以读取你的思想。一种可以像骑行头盔一样佩戴的特殊脑扫描仪，其灵敏度极高，能够检测到患者大脑中单个神经元的电信号，从而使研究人员能够实时“看到”大脑的过程。该设备在分析自闭症、癫痫、痴呆症和精神分裂症等多种神经系统疾病方面已经证明了其有效性，并且比其他已建立的成像技术（如功能性磁共振成像）更不具侵入性，因为后者要求患者在嘈杂、封闭的机器内长时间保持静止。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “实时‘看到’大脑的过程” is understandable but awkward; “脑部活动” or “大脑活动” would be more natural.

### Courier-en / chain-b9d3ae9ef10504164762b0f0f795d83b8c39ae51734775e60e2ef3ad80e22637 / column

Source refs: p4#9 → p4#10

原文：

> These practices represent entire knowledge systems. They encode, preserve, and transmit understanding across generations. Today, Indigenous communities worldwide are defending their rights to protect such cultural heritage while actively making the case of traditional knowledge systems as parallel scientific frameworks. As Fijian researcher Salanieta Kitolelei noted at the 2025 Second Pacific Island Ocean Conference in Honiara, Solomon Islands: “It is the same thing — we just use a different language to talk about the same thing.”

拼接译文：

> 这些实践代表了完整的知识体系。它们编码、保存并传递跨代的理解。如今，全球的土著社区正在捍卫他们保护这种文化遗产的权利，同时积极主张传统知识体系作为平行的科学框架。正如斐济研究员萨拉尼塔·基托雷雷在2025年第二届太平洋岛国海洋会议上所指出的那样：“这都是一样的事情——我们只是用不同的语言来谈论同样的事情。”

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “传递跨代的理解” is understandable but somewhat literal and awkward; a more natural rendering would be “代代传承知识” or similar.

### Courier-en / chain-bb259157de175710158b83efc171f4c1cc3bd849f9e5f6bb5a32da3dc02b9749 / page

Source refs: p2#3 → p3#1

原文：

> How Indigenous knowledge drives scientific discover y

拼接译文：

> 土著知识如何推动科学发现

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### Courier-en / chain-bd3b8f5e21564575d76a923e2a3ea7214473fd6637fc1e84e9f46ccd08a3d3ec / column

Source refs: p5#4 → p5#1

原文：

> Dawn gives off an odour of ferrous humidity mingled with brazier smoke. The Paumari, an Indigenous people of about two thousand souls living in the vast region of Amazonas state in the north-west of the country, have a way of defining themselves that can’t be found in any scientific textbook: “We are the people of the water, the only ones who truly live within it.” When the population of pirarucus, the world’s largest freshwater fish, fell to just 266 adult specimens in 2009, the Paumari faced an existential threat.

拼接译文：

> 黎明散发着铁质湿气与炉火烟雾交织的气味。保马里，生活在国家西北部亚马逊州广阔地区的约两千名土著人民，有一种无法在任何科学教科书中找到的自我定义方式：“我们是水之民，唯一真正生活在水中的人。”当世界上最大的淡水鱼皮拉鲁库的数量在2009年降至仅266条成年个体时，保马里面临着生存威胁。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “铁质湿气” and “约两千名土著人民” are understandable but somewhat unnatural collocations in Chinese; “266条成年个体” is also mildly awkward.

### Courier-en / chain-d21292f34c5f76002141470ce06de542343e85cf22456f65854c1a7b5beab10b / column

Source refs: p6#10 → p6#5

原文：

> This quantum entanglement is far from being a novel phenomenon that only happens rarely in nature, nor is it restricted to a “spooky” telepathic connection between two separated particles. Rather, it is one of the most, if not <style id='1'>the</style> most, prevalent process in the entire Universe. Everything everywhere down in the quantum realm is constantly getting entangled and unentangled with everything else, all the time. The new quantum revolution, which involves technologies that make direct use of quantum superposition and entanglement, is already well underway and will without doubt transform our world.

拼接译文：

> 这种量子纠缠远非自然界中偶尔发生的新现象，也不仅限于两个分离粒子之间的“神秘”心灵感应连接。相反，它是整个宇宙中最普遍的过程之一，如果不是<style id='1'>最</style>普遍的话。量子领域中的一切事物始终在与其他一切事物不断纠缠和解缠。涉及直接利用量子叠加和纠缠的技术的新量子革命已经在进行中，毫无疑问将改变我们的世界。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “始终在与其他一切事物不断纠缠和解缠” combines “始终” and “不断” redundantly and is mildly awkward, although the meaning remains clear.

### Courier-en / chain-f437e8c32f8a034f0d3b2771bc25f8c7dd4ad804435735c25d936a546c76d099 / page

Source refs: p7#4 → p8#8

原文：

> Not all commercial use of Indigenous knowledge linked to genetic resources constitutes biopiracy; some projects are mutually beneficial. For instance, the Indjalandji-Dhidhanu people in Australia have worked with researchers at the University of Queensland to build upon their Indigenous knowledge of spinifex, a hardy perennial tussock grass tradition- ally used for a variety of purposes. The collaborative research agreement includes provisions for benefit sharing. A spinoff company is now developing medical gels from cellulose nanofibers extracted from spinifex, and a composite material from the grass has been patented. Benefits that have already been shared under the agreement include employment opportunities for First Nations youth and funding for training and educational opportunities for Indigenous Australians.

拼接译文：

> 并非所有与遗传资源相关的土著知识的商业使用都构成生物盗窃；一些项目是互利的。例如，澳大利亚的印贾兰吉-迪迪哈努人民与昆士兰大学的研究人员合作，基于他们对尖叶草的土著知识进行研究，尖叶草是一种耐旱的多年生丛生草，传统上用于多种用途。该合作研究协议包括利益分享的条款。现在，一家衍生公司正在开发从尖叶草提取的纤维素纳米纤维制成的医疗凝胶，并且该草的复合材料已获得专利。根据协议，已经分享的利益包括为第一民族青年提供的就业机会以及为土著澳大利亚人提供的培训和教育机会的资金。

打分：adequacy=4 / fluency=4 / coherence=4 / penalty=0

Flags：omission=false / duplication=false / boundary_break=false

错误：

none

### FD-en-v2 / chain-1a3e54fe322e416620c71a2d924d95aadf11bc690d0ea542d6b5ae3964fdc854 / column

Source refs: p9#18 → p9#20

原文：

> Switzerland replaces its banknotes every 15–20 years. The forthcoming series—the bank’s 10th—preserves another Swiss peculiarity, the 1,000 franc bill (about $1,250), the world’s larg- est denomination in active circulation.

拼接译文：

> 瑞士每15到20年更换一次纸币。即将推出的系列是该银行的第十套，保留了另一个瑞士的独特之处，即1,000法郎纸币（约合1,250美元），这是世界上流通中面额最大的纸币。

打分：adequacy=4 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- fluency/style / minor: “另一个瑞士的独特之处”语序略显生硬，更自然的表达是“瑞士的另一独特之处”。

### FD-en-v2 / chain-9d60894dc6a4bee26149b84f9a068833bfa3f8238b318a733ea6d051bcb93832 / column

Source refs: p6#9 → p6#12

原文：

> As well as war-hit countries in the Per- sian Gulf, Georgieva said that sub-Saharan Africa and small island states were among the most exposed, citing heavy reliance on fuel imports and rising food and fertilizer costs that are worsening poverty and food insecurity. Island econo- mies at the end of global shipping routes also face heightened risks of fuel shortages, she said.

拼接译文：

> 乔治娃表示，除了受到战争影响的波斯湾国家，撒哈拉以南非洲和小岛屿国家也是最脆弱的地区之一，原因在于对燃料进口的高度依赖以及不断上涨的食品和化肥成本，这些因素正在加剧贫困和食品不安全。她指出，位于全球航运路线末端的岛屿经济体也面临着燃料短缺的更大风险。

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/style / minor: “撒哈拉以南非洲和小岛屿国家也是最脆弱的地区之一”将复数主体笼统地表述为“地区之一”，未准确保留“among the most exposed”的并列和范围含义，虽不影响整体理解。

### FD-en-v2 / chain-b91d9aaaac7b915d5bea39be2764dca9d5f576f8127f0f8bd8dd7cbf1593311d / column

Source refs: p6#6 → p6#7

原文：

> Speaking ahead of the IMF’s spring meetings in April, Georgieva said the con- flict had cut global oil and gas flows, driv- ing up energy prices and disrupting sup-ply chains. “A resilient world economy is being tested again by the war in the Mid- dle East,” she said. She warned that there would be “no neat and clean return” to the prewar situation.

拼接译文：

> 在国际货币基金组织四月春季会议之前，乔治娃表示，冲突切断了全球的石油和天然气流动，导致能源价格上涨并扰乱了供应链。她说：“中东战争再次考验着一个有韧性的世界经济。”她警告说，战前的局势将“不会有整洁而清晰的回归”。

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/fluency / minor: “不会有整洁而清晰的回归” is a literal and awkward rendering of “no neat and clean return to the prewar situation,” and slightly misrepresents the return as belonging to the prewar situation itself.

### ITU-zh / chain-197c96fd45bfa933e3ebfef82333ae807e5d9e3306fc9cd719de18e20048d152 / column

Source refs: p7#4 → p7#5

原文：

> “世界无线电通信大会的复杂性日益增加,其 原因在于,大量无线电通信服务需要为新的应用而使用频谱和轨道资源;在于研究组可 用于开展共用和兼容性研究的时间有限;而 且在于每个成员国的需求不同”,赵表示。

拼接译文：

> The complexity of the "World Radiocommunication Conference" is increasing, due to the need for a large number of radiocommunication services to utilize spectrum and orbital resources for new applications; the limited time available for study groups to conduct shared and compatibility research; and the differing needs of each member country," Zhao stated.

打分：adequacy=3 / fluency=3 / coherence=4 / penalty=1

Flags：omission=false / duplication=false / boundary_break=false

错误：

- accuracy/fluency / minor: “shared and compatibility research” is awkward and does not naturally express “共用和兼容性研究,” which is better rendered as “spectrum-sharing and compatibility studies.” The quotation marks also incorrectly enclose only the conference name rather than the full quoted statement.
