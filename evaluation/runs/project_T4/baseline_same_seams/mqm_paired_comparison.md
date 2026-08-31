# baseline vs T4 MQM v2 同接缝配对比较

- prompt v2 SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f`
- selected model: `gpt-5.6-luna`
- model parameters: `{'max_completion_tokens': 1200, 'max_retries': 0, 'reasoning_effort': 'medium'}`
- chains (C): 17
- members (M): 35
- scoring coverage: 17/17
- baseline mapping coverage: 35/35

| document | chains | metric | baseline | T4 | delta | winner |
|---|---:|---|---:|---:|---:|---|
| Courier-en | 13 | adequacy | 2.923077 | 3.615385 | 0.692308 | T4 |
| Courier-en | 13 | boundary_break | 0.384615 | 0.000000 | -0.384615 | T4 |
| Courier-en | 13 | coherence | 3.307692 | 4.000000 | 0.692308 | T4 |
| Courier-en | 13 | duplication | 0.000000 | 0.000000 | 0.000000 | TIE |
| Courier-en | 13 | fluency | 2.846154 | 3.538462 | 0.692308 | T4 |
| Courier-en | 13 | omission | 0.153846 | 0.076923 | -0.076923 | T4 |
| Courier-en | 13 | penalty | 3.153846 | 0.846154 | -2.307692 | T4 |
| FD-en-v2 | 3 | adequacy | 3.666667 | 3.333333 | -0.333333 | BASELINE |
| FD-en-v2 | 3 | boundary_break | 0.000000 | 0.000000 | 0.000000 | TIE |
| FD-en-v2 | 3 | coherence | 4.000000 | 4.000000 | 0.000000 | TIE |
| FD-en-v2 | 3 | duplication | 0.000000 | 0.000000 | 0.000000 | TIE |
| FD-en-v2 | 3 | fluency | 3.333333 | 3.000000 | -0.333333 | BASELINE |
| FD-en-v2 | 3 | omission | 0.000000 | 0.000000 | 0.000000 | TIE |
| FD-en-v2 | 3 | penalty | 0.666667 | 1.000000 | 0.333333 | BASELINE |
| ITU-zh | 1 | adequacy | 4.000000 | 3.000000 | -1.000000 | BASELINE |
| ITU-zh | 1 | boundary_break | 0.000000 | 0.000000 | 0.000000 | TIE |
| ITU-zh | 1 | coherence | 4.000000 | 4.000000 | 0.000000 | TIE |
| ITU-zh | 1 | duplication | 0.000000 | 0.000000 | 0.000000 | TIE |
| ITU-zh | 1 | fluency | 4.000000 | 3.000000 | -1.000000 | BASELINE |
| ITU-zh | 1 | omission | 0.000000 | 0.000000 | 0.000000 | TIE |
| ITU-zh | 1 | penalty | 0.000000 | 1.000000 | 1.000000 | BASELINE |
| ALL | 17 | adequacy | 3.117647 | 3.529412 | 0.411765 | T4 |
| ALL | 17 | boundary_break | 0.294118 | 0.000000 | -0.294118 | T4 |
| ALL | 17 | coherence | 3.470588 | 4.000000 | 0.529412 | T4 |
| ALL | 17 | duplication | 0.000000 | 0.000000 | 0.000000 | TIE |
| ALL | 17 | fluency | 3.000000 | 3.411765 | 0.411765 | T4 |
| ALL | 17 | omission | 0.117647 | 0.058824 | -0.058824 | T4 |
| ALL | 17 | penalty | 2.529412 | 0.882353 | -1.647059 | T4 |

### Courier-en / chain-bb259157de175710158b83efc171f4c1cc3bd849f9e5f6bb5a32da3dc02b9749 / page

Source refs: p2#3 → p3#1

原文：

> How Indigenous knowledge drives scientific discover y

baseline 拼接译文：

> 土著知识如何驱动科学发现

T4 拼接译文：

> 土著知识如何推动科学发现

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 0 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### Courier-en / chain-b9d3ae9ef10504164762b0f0f795d83b8c39ae51734775e60e2ef3ad80e22637 / column

Source refs: p4#9 → p4#10

原文：

> These practices represent entire knowledge systems. They encode, preserve, and transmit understanding across generations. Today, Indigenous communities worldwide are defending their rights to protect such cultural heritage while actively making the case of traditional knowledge systems as parallel scientific frameworks. As Fijian researcher Salanieta Kitolelei noted at the 2025 Second Pacific Island Ocean Conference in Honiara, Solomon Islands: “It is the same thing — we just use a different language to talk about the same thing.”

baseline 拼接译文：

> 这些实践代表了完整的知识体系。它们编码、保存并传递跨代的理解。如今，原住民社区在全球范围内捍卫他们保护这种文化遗产的权利，同时积极主张传统知识体系作为平行的科学框架。正如斐济研究员Salanieta Kitolelei在2025年所罗门群岛霍尼亚拉举行的第二届太平洋岛屿海洋会议上所指出的：“这是同一件事——我们只是用不同的语言来谈论同一件事。”

T4 拼接译文：

> 这些实践代表了完整的知识体系。它们编码、保存并传递跨代的理解。如今，全球的土著社区正在捍卫他们保护这种文化遗产的权利，同时积极主张传统知识体系作为平行的科学框架。正如斐济研究员萨拉尼塔·基托雷雷在2025年第二届太平洋岛国海洋会议上所指出的那样：“这都是一样的事情——我们只是用不同的语言来谈论同样的事情。”

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### Courier-en / chain-2a195b6b201c13fa3be4edc23e3fa9e0bb165e4b7714ef116010f779917c1d1c / column

Source refs: p4#20 → p4#21

原文：

> LINKS aims to build dialogue among Indigenous and local knowledge holders, natural and social scientists, resource managers and decision-makers to secure an active and equitable role for local communities in governance. The programme aims to strengthen knowledge transmission of elders’ knowledge, and to find a balance between community- based knowledge and global knowledge in formal science.

baseline 拼接译文：

> LINKS旨在建立土著和地方知识持有者之间的对话，自然和社会科学家、资源管理者和决策者之间的对话，以确保地方社区在治理中发挥积极和公平的作用。该计划旨在加强长者知识的传承，并在社区知识与全球知识之间找到一种平衡，以融入正式科学中。

T4 拼接译文：

> LINKS旨在促进土著和地方知识持有者、自然和社会科学家、资源管理者以及决策者之间的对话，以确保地方社区在治理中发挥积极和公平的作用。该项目旨在加强长者知识的传承，并在社区基础知识与正式科学中的全球知识之间找到平衡。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 3 | 1 |
| fluency | 3 | 4 | 1 |
| coherence | 3 | 4 | 1 |
| penalty | 6 | 1 | -5 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### Courier-en / chain-2094799736f4f390079e131da83f043e569d62fb85fe41ef6157afb43cdf3ebc / column

Source refs: p4#4 → p4#6 → p4#8

原文：

> There are many more examples of how traditional knowledge has proven its worth, in areas as diverse as water management, agroforestry, health and fishing. Far more than a collection of techniques, these practices are also an expression of a worldview. Textile creation, for instance, has served as another form of navigation, this time in a spiritual sense. The woven skirts of Micronesia’s Outer Islands and the strip-weaving traditions of Ghana and Nigeria map community knowledge and cultural identity into symbolic pattern language.

baseline 拼接译文：

> 还有许多其他例子说明在各个不同领域中证明了其价值农林业、健康和渔业。这些实践远不止是一系列技术的集合，它们也是一种世界观的表达。例如，纺织品的创作在精神层面上提供了另一种导航方式。密克罗尼西亚外岛的编织裙和加纳及尼日利亚的条纹编织传统将社区知识和文化身份融入象征性的图案语言中。

T4 拼接译文：

> 传统知识在水管理、农林业、健康和渔业等多个领域证明了其价值的例子还有很多。这些实践不仅仅是一系列技术的集合，更是世界观的体现。例如，纺织品的创作在精神层面上也作为另一种导航方式。密克罗尼西亚外岛的编织裙子以及加纳和尼日利亚的条纹编织传统，将社区知识和文化认同映射成象征性的图案语言。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 3 | 1 |
| fluency | 2 | 3 | 1 |
| coherence | 3 | 4 | 1 |
| penalty | 5 | 2 | -3 |
| omission | 1 | 0 | -1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### Courier-en / chain-4edcd9c0b6db258e2b89c0f08b68f783d2eb7175d8cd00527e39c85cd3d6f017 / column

Source refs: p4#11 → p4#12

原文：

> Traditional Indigenous knowledge has gained recognition in recent years, thanks notably to international instruments like the United Nations Declaration on the Rights of Indigenous Peoples — but it is nonetheless threatened by cultural and commercial appropriation.

baseline 拼接译文：

> 传统的原住民知识近年来获得了认可，这主要得益于国际工具，如《联合国土著人民权利宣言》——但它仍然面临文化和商业挪用的威胁。

T4 拼接译文：

> 传统的土著知识近年来获得了认可，这在很大程度上得益于国际文书，如《联合国土著人民权利宣言》——但它仍然受到文化和商业挪用的威胁。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 3 | -1 |
| fluency | 3 | 4 | 1 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### Courier-en / chain-08dfd19892f672418cfe178b1afd6904ba332acbafa924d494885dcd1a78369e / column

Source refs: p4#22 → p4#23

原文：

> Among other roles, the LINKS programme currently hosts the Indigenous and Local Knowledge Technical Support Unit of IPBES (the Intergovernmental Science- Policy Platform on Biodiversity and Ecosystems Services). In this role, it provides support and expert advice to help IPBES better include Indigenous and local knowledge in its assessments.

baseline 拼接译文：

> LINKS 计划目前的角色之一是主持原住民和IPBES（政府间生物多样性与生态系统服务科学政策平台）的地方知识技术支持单位。在此角色中，它提供支持和专家建议，以帮助IPBES更好地在其评估中纳入土著和地方知识。

T4 拼接译文：

> 在其他角色中，LINKS计划目前承办国际政府间生物多样性和生态系统服务科学政策平台（IPBES）的土著和地方知识技术支持单位。在这个角色中，它提供支持和专家建议，以帮助IPBES更好地将土著和地方知识纳入其评估中。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 4 | 2 |
| fluency | 3 | 3 | 0 |
| coherence | 3 | 4 | 1 |
| penalty | 5 | 1 | -4 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### Courier-en / chain-7dc6fa7387ff19729850e8bef93e1749f2f675125c1ee407b351b1be39dcb3ec / column

Source refs: p5#5 → p5#3

原文：

> On the Purus River, as the light fades and the heat lingers over the water, a pirarucu fish comes to the surface to gulp some air. This sound — deep, damp, ancestral — revives a pulse that this land had almost lost. “Nature was begging for our help,” recalls Chico Paumari, a young fisherman. “We would arrive at the lake to find there was nothing left. It was heartbreaking to see our food supply exhausted. We didn’t know how to feed our children.”

baseline 拼接译文：

> <style id='1'>在</style>普鲁斯河上，当光线渐渐消退而热气仍在水面徘徊时，一条巨骨舌鱼浮出水面，吸了一口空气。这种声音——深沉、潮湿、古老——唤醒了这片土地几乎失去的脉动。“大自然在向我们求助，”年轻渔夫奇科·帕乌马里回忆道。“我们到达湖边时，发现什么都没有了。看到我们的食物供应耗尽，令人心碎。我们不知道如何养活我们的孩子。

T4 拼接译文：

> 在普鲁斯河上，随着光线逐渐消退，热气在水面上弥漫，一条皮拉鲁库鱼浮出水面，吞咽一些空气。这声音——深沉、潮湿、古老——唤醒了这片土地几乎失去的脉动。“大自然在乞求我们的帮助，”年轻渔民奇科·保马里回忆道。“我们到达湖边时发现什么都没有了。看到我们的食物供应耗尽，令人心碎。我们不知道如何养活我们的孩子。”

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 3 | 4 | 1 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 0 | -1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### Courier-en / chain-bd3b8f5e21564575d76a923e2a3ea7214473fd6637fc1e84e9f46ccd08a3d3ec / column

Source refs: p5#4 → p5#1

原文：

> Dawn gives off an odour of ferrous humidity mingled with brazier smoke. The Paumari, an Indigenous people of about two thousand souls living in the vast region of Amazonas state in the north-west of the country, have a way of defining themselves that can’t be found in any scientific textbook: “We are the people of the water, the only ones who truly live within it.” When the population of pirarucus, the world’s largest freshwater fish, fell to just 266 adult specimens in 2009, the Paumari faced an existential threat.

baseline 拼接译文：

> 黎明散发出一种铁锈般的潮湿气味，夹杂着火盆的烟雾。帕乌马里人是生活在该国西北部亚马孙州广阔地区的一个约两千人的土著民族，他们有一种定义自己的方式，这种方式无法在其他地方找到。在任何科学教科书中：“我们是水中的人，是唯一真正生活在其中的人。” 当世界上最大的淡水鱼——巨骨舌鱼的数量在2009年下降到仅266只成年标本时，Paumari人面临着生存威胁。

T4 拼接译文：

> 黎明散发着铁质湿气与炉火烟雾交织的气味。保马里，生活在国家西北部亚马逊州广阔地区的约两千名土著人民，有一种无法在任何科学教科书中找到的自我定义方式：“我们是水之民，唯一真正生活在水中的人。”当世界上最大的淡水鱼皮拉鲁库的数量在2009年降至仅266条成年个体时，保马里面临着生存威胁。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 4 | 2 |
| fluency | 2 | 3 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 6 | 1 | -5 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### Courier-en / chain-d21292f34c5f76002141470ce06de542343e85cf22456f65854c1a7b5beab10b / column

Source refs: p6#10 → p6#5

原文：

> This quantum entanglement is far from being a novel phenomenon that only happens rarely in nature, nor is it restricted to a “spooky” telepathic connection between two separated particles. Rather, it is one of the most, if not <style id='1'>the</style> most, prevalent process in the entire Universe. Everything everywhere down in the quantum realm is constantly getting entangled and unentangled with everything else, all the time. The new quantum revolution, which involves technologies that make direct use of quantum superposition and entanglement, is already well underway and will without doubt transform our world.

baseline 拼接译文：

> 这种量子纠缠远非一种在自然界中罕见的新现象，也不仅限于两个分离粒子之间的“神秘”心灵感应连接。相反，它是整个宇宙中最普遍的过程之一，甚至可以说是<style id='1'>最</style>普遍的过程之一。无处不在的万物在量子领域中不断与其他一切纠缠和解纠缠。涉及直接利用量子叠加和纠缠的技术的新量子革命已经在稳步进行中，毫无疑问将会改变我们的世界。

T4 拼接译文：

> 这种量子纠缠远非自然界中偶尔发生的新现象，也不仅限于两个分离粒子之间的“神秘”心灵感应连接。相反，它是整个宇宙中最普遍的过程之一，如果不是<style id='1'>最</style>普遍的话。量子领域中的一切事物始终在与其他一切事物不断纠缠和解缠。涉及直接利用量子叠加和纠缠的技术的新量子革命已经在进行中，毫无疑问将改变我们的世界。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### Courier-en / chain-b2c73d0ead297bfaf32caf70e05f5e2d5044849984352f96268aaf11af70ab6f / column

Source refs: p6#8 → p6#3

原文：

> There are even quantum sensors that can read your thoughts. A special brain scanner that can be worn like a cycle helmet is so sensitive it can detect the electrical firing of individual neurons inside a patient’s brain, enabling researchers to “see” brain processes in real time. This device is already proving useful in analyzing a range of neurological disorders such as autism, epilepsy, dementia, and schizophrenia and is far less intrusive than other established imaging techniques like functional MRI where the patient has to lie very still for a lengthy period inside a noisy, claustrophobic machine.

baseline 拼接译文：

> 甚至还有能够读取你思想的量子传感器。一种可以像骑行头盔一样佩戴的特殊脑部扫描仪，其灵敏度高到可以检测到患者大脑中单个神经元的电活动，使研究人员能够实时“看到”大脑过程。该设备在分析自闭症、癫痫、痴呆症和精神分裂症等多种神经系统疾病方面已经证明了其有用性，并且比其他已建立的成像技术（如功能性MRI）对患者的侵入性要小得多，因为后者需要患者躺得非常在一个嘈杂、令人感到幽闭的机器内长时间保持静止。

T4 拼接译文：

> 甚至有量子传感器可以读取你的思想。一种可以像骑行头盔一样佩戴的特殊脑扫描仪，其灵敏度极高，能够检测到患者大脑中单个神经元的电信号，从而使研究人员能够实时“看到”大脑的过程。该设备在分析自闭症、癫痫、痴呆症和精神分裂症等多种神经系统疾病方面已经证明了其有效性，并且比其他已建立的成像技术（如功能性磁共振成像）更不具侵入性，因为后者要求患者在嘈杂、封闭的机器内长时间保持静止。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 2 | 3 | 1 |
| coherence | 4 | 4 | 0 |
| penalty | 5 | 1 | -4 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### Courier-en / chain-f437e8c32f8a034f0d3b2771bc25f8c7dd4ad804435735c25d936a546c76d099 / page

Source refs: p7#4 → p8#8

原文：

> Not all commercial use of Indigenous knowledge linked to genetic resources constitutes biopiracy; some projects are mutually beneficial. For instance, the Indjalandji-Dhidhanu people in Australia have worked with researchers at the University of Queensland to build upon their Indigenous knowledge of spinifex, a hardy perennial tussock grass tradition- ally used for a variety of purposes. The collaborative research agreement includes provisions for benefit sharing. A spinoff company is now developing medical gels from cellulose nanofibers extracted from spinifex, and a composite material from the grass has been patented. Benefits that have already been shared under the agreement include employment opportunities for First Nations youth and funding for training and educational opportunities for Indigenous Australians.

baseline 拼接译文：

> 并非所有与遗传资源相关的土著知识的商业使用都构成生物剽窃；有些项目是互利的。例如，澳大利亚的Indjalandji-Dhidhanu人就与昆士兰大学的研究人员合作，基于他们对spinifex（一种传统上用于多种用途的耐旱多年生草丛）的土著知识进行研究。该合作研究协议包括利益分享的条款。一家衍生公司目前正在开发从spinifex中提取的纤维素纳米纤维制成的医用凝胶，以及一种复合材料。草地已经被申请了专利。根据协议，已经共享的利益包括为第一民族青年提供的就业机会，以及为澳大利亚原住民提供的培训和教育机会的资金。

T4 拼接译文：

> 并非所有与遗传资源相关的土著知识的商业使用都构成生物盗窃；一些项目是互利的。例如，澳大利亚的印贾兰吉-迪迪哈努人民与昆士兰大学的研究人员合作，基于他们对尖叶草的土著知识进行研究，尖叶草是一种耐旱的多年生丛生草，传统上用于多种用途。该合作研究协议包括利益分享的条款。现在，一家衍生公司正在开发从尖叶草提取的纤维素纳米纤维制成的医疗凝胶，并且该草的复合材料已获得专利。根据协议，已经分享的利益包括为第一民族青年提供的就业机会以及为土著澳大利亚人提供的培训和教育机会的资金。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 4 | 2 |
| fluency | 3 | 4 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 5 | 0 | -5 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### Courier-en / chain-04ed20197273619151b4bbaf98a6e6b9d467e331b634a1bed2355ebc01bada18 / column

Source refs: p8#12 → p8#4

原文：

> For most of human history, interna- tion al law treated such biological resources as the “common heritage of humankind”, meaning that anyone could obtain and use them without needing to obtain permission or to share benefits with resource providers. However, with new developments in the science of genetics starting in the mid-twentieth century, products based on or derived from biodiversity came to be understood as “genetic resources”. This corresponded with new ways of assigning value to the components of biodiversity based on potential, rather than only actual uses.

baseline 拼接译文：

> 在人类历史的大部分时间里，国际法将此类生物资源视为“人类共同遗产”，这意味着任何人都可以获取和使用它们，而无需获得许可或分享利益。与资源提供者合作。然而，随着二十世纪中期遗传学科学的新发展，基于或衍生自生物多样性的产品被理解为“遗传资源”。这与基于潜在用途而非仅实际用途为生物多样性成分赋予价值的新方式相对应。

T4 拼接译文：

> 在人类历史的大部分时间里，国际法将这些生物资源视为“人类共同遗产”，这意味着任何人都可以在不需要获得许可或与资源提供者分享利益的情况下获取和使用它们。然而，随着二十世纪中叶基因科学的新发展，基于生物多样性或从中衍生的产品被理解为“遗传资源”。这与基于潜在价值而非仅仅是实际用途的新方式相对应，赋予了生物多样性成分新的价值。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 3 | 1 |
| fluency | 2 | 4 | 2 |
| coherence | 2 | 4 | 2 |
| penalty | 5 | 1 | -4 |
| omission | 1 | 0 | -1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### Courier-en / chain-2e23feadc924099b9aa1920421ddf3a98f1e51996f91b9291555a23e4f4f5530 / column

Source refs: p8#7 → p8#1

原文：

> The reinforced international framework of rules and agreements, built over the past 30 years, has brought about some positive change. Today, many countries require prospective users of Indigenous knowledge to first secure clear consent from the knowledge holders and sign agreements detailing how benefits will be shared.

baseline 拼接译文：

> 过去30年间建立的强化国际规则和协议框架，已经带来了一些积极的变化。如今，许多国家要求潜在的原住民知识使用者首先获得知识持有者的明确同意，并签署详细说明利益如何分享的协议。

T4 拼接译文：

> 过去30年建立的强化国际规则和协议框架带来了积极的变化。如今，许多国家要求潜在的土著知识使用者首先获得知识持有者的明确同意，并签署详细说明如何分享利益的协议。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 3 | -1 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 1 | 1 |
| omission | 0 | 1 | 1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### FD-en-v2 / chain-9d60894dc6a4bee26149b84f9a068833bfa3f8238b318a733ea6d051bcb93832 / column

Source refs: p6#9 → p6#12

原文：

> As well as war-hit countries in the Per- sian Gulf, Georgieva said that sub-Saharan Africa and small island states were among the most exposed, citing heavy reliance on fuel imports and rising food and fertilizer costs that are worsening poverty and food insecurity. Island econo- mies at the end of global shipping routes also face heightened risks of fuel shortages, she said.

baseline 拼接译文：

> 乔治耶娃表示，除了波斯湾的战乱国家外，撒哈拉以南非洲和小岛屿国家也是最容易受到影响的地区之一，她指出这些地区对燃料进口的高度依赖以及不断上涨的食品和化肥成本。这些成本正在加剧贫困和粮食不安全。她说，位于全球航运路线末端的岛屿经济体也面临燃料短缺的更大风险。

T4 拼接译文：

> 乔治娃表示，除了受到战争影响的波斯湾国家，撒哈拉以南非洲和小岛屿国家也是最脆弱的地区之一，原因在于对燃料进口的高度依赖以及不断上涨的食品和化肥成本，这些因素正在加剧贫困和食品不安全。她指出，位于全球航运路线末端的岛屿经济体也面临着燃料短缺的更大风险。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 3 | -1 |
| fluency | 4 | 3 | -1 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 1 | 1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### FD-en-v2 / chain-b91d9aaaac7b915d5bea39be2764dca9d5f576f8127f0f8bd8dd7cbf1593311d / column

Source refs: p6#6 → p6#7

原文：

> Speaking ahead of the IMF’s spring meetings in April, Georgieva said the con- flict had cut global oil and gas flows, driv- ing up energy prices and disrupting sup-ply chains. “A resilient world economy is being tested again by the war in the Mid- dle East,” she said. She warned that there would be “no neat and clean return” to the prewar situation.

baseline 拼接译文：

> 在国际货币基金组织四月春季会议前，格奥尔基耶娃表示，冲突已经削减了全球石油和天然气的流动，推高了能源价格并扰乱了供应链。她说：“一个有韧性的世界经济再次受到中东战争的考验。”她警告称，不会有“整洁和干净的回归”到战前的情况。

T4 拼接译文：

> 在国际货币基金组织四月春季会议之前，乔治娃表示，冲突切断了全球的石油和天然气流动，导致能源价格上涨并扰乱了供应链。她说：“中东战争再次考验着一个有韧性的世界经济。”她警告说，战前的局势将“不会有整洁而清晰的回归”。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 3 | 0 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### FD-en-v2 / chain-1a3e54fe322e416620c71a2d924d95aadf11bc690d0ea542d6b5ae3964fdc854 / column

Source refs: p9#18 → p9#20

原文：

> Switzerland replaces its banknotes every 15–20 years. The forthcoming series—the bank’s 10th—preserves another Swiss peculiarity, the 1,000 franc bill (about $1,250), the world’s larg- est denomination in active circulation.

baseline 拼接译文：

> 瑞士每隔15到20年更换一次纸币。即将推出的系列——该银行的第十套——保留了另一个瑞士的独特之处，即1,000法郎纸币（约1,250美元），这是全球流通中面额最大的纸币。

T4 拼接译文：

> 瑞士每15到20年更换一次纸币。即将推出的系列是该银行的第十套，保留了另一个瑞士的独特之处，即1,000法郎纸币（约合1,250美元），这是世界上流通中面额最大的纸币。

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### ITU-zh / chain-197c96fd45bfa933e3ebfef82333ae807e5d9e3306fc9cd719de18e20048d152 / column

Source refs: p7#4 → p7#5

原文：

> “世界无线电通信大会的复杂性日益增加,其 原因在于,大量无线电通信服务需要为新的应用而使用频谱和轨道资源;在于研究组可 用于开展共用和兼容性研究的时间有限;而 且在于每个成员国的需求不同”,赵表示。

baseline 拼接译文：

> “The complexity of the World Radiocommunication Conference is increasing due to the need for a large number of radiocommunication services to use spectrum and orbital resources for new applications; due to the limited time available for study groups to conduct sharing and compatibility studies; and due to the differing needs of each member state,” Zhao stated.

T4 拼接译文：

> The complexity of the "World Radiocommunication Conference" is increasing, due to the need for a large number of radiocommunication services to utilize spectrum and orbital resources for new applications; the limited time available for study groups to conduct shared and compatibility research; and the differing needs of each member country," Zhao stated.

| metric | baseline | T4 | delta=T4-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 3 | -1 |
| fluency | 4 | 3 | -1 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 1 | 1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |
