# NEA project output vs unchanged BabelDOC GPT-4o baseline

This report covers one 24-page EN_TO_ZH publication only. Its paired differences are observations for this publication and are not a corpus-level or general product claim.

## Run identity and frozen inputs

| item | project | baseline |
|---|---|---|
| code | HEAD `None`; babeldoc tree `None` | unchanged `babeldoc.main:cli`; GPT-4o; one process |
| source | `91c8dacf4096d86fbccc964cbcd624ccdd499bb49d02bd0864f5e76fe3da67f9` / 24 pages | `91c8dacf4096d86fbccc964cbcd624ccdd499bb49d02bd0864f5e76fe3da67f9` / 24 pages |
| target | `46c0ada68f60e1f89b8cbf2322bad0b3f694f5230ae774b9670d375acd5c0d9e` / 24 pages | `f1d1d2af14cea9d3666c521458412c2fcd80e7b9cf00851a6c4e5730be18371b` / 24 pages |
| glossary | decisions `2880c2d63b492f10739bc64f5759b84374ecafebfd5dc33fb29194fa52406568` / 37 terms | CSV `90569feeb919a299386f351df6ab9a7ba7608160020b14df0fb4cc276d1dd30d` / 37 terms |
| MQM | `gpt-5.6-luna`; prompt `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f` | same model, prompt, reasoning, and schema |

The baseline argv contains `--no-auto-extract-glossary` and the frozen `NEA_terms.csv`; the API key is absent from argv and manifests.

## Per-page layout and visible quality

| page | project overlap/alignment/visual | baseline overlap/alignment/visual | deltas (P−B) | project defects | baseline defects |
|---:|---|---|---|---|---|
| 1 | 1.328737 / 0.002187 / N/A | 1.199091 / 0.003288 / N/A | 0.129646 / -0.001102 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 2 | 0.076387 / 0.001609 / N/A | 0.075295 / 0.000382 / N/A | 0.001091 / 0.001227 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 3 | 1.828907 / 0.002922 / N/A | 2.131922 / 0.002185 / N/A | -0.303014 / 0.000737 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 4 | 0.216765 / 0.00293 / N/A | 0.189074 / 0.003061 / N/A | 0.027691 / -0.000131 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 5 | 0.001828 / 0.00006 / N/A | 0.059085 / 0.000037 / N/A | -0.057257 / 0.000023 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 6 | 0.090705 / 0.000172 / N/A | 0.100273 / 0.000402 / N/A | -0.009568 / -0.00023 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 7 | 0.247301 / 0.005055 / N/A | 0.260059 / 0.00861 / N/A | -0.012758 / -0.003555 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 8 | 0.277385 / 0.002867 / N/A | 0.284899 / 0.004824 / N/A | -0.007513 / -0.001957 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 9 | 0.149878 / 0.000001 / N/A | 0.05378 / 0.000064 / N/A | 0.096098 / -0.000063 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 10 | 0.132085 / 0.00259 / N/A | 0.048855 / 0.00218 / N/A | 0.08323 / 0.00041 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 11 | 0 / 0.00085 / N/A | 0 / 0.000144 / N/A | 0 / 0.000706 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 12 | 0.17468 / 0.004046 / N/A | 0.10779 / 0.00462 / N/A | 0.066891 / -0.000574 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 13 | 0.012906 / 0.001608 / N/A | 0.014441 / 0.001627 / N/A | -0.001534 / -0.000019 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 14 | 0.098118 / 0.001035 / N/A | 0.061195 / 0.00114 / N/A | 0.036923 / -0.000105 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 15 | 0 / 0.000699 / N/A | 0 / 0.000101 / N/A | 0 / 0.000598 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 16 | 1.250955 / 0.00767 / N/A | 1.16294 / 0.006537 / N/A | 0.088015 / 0.001134 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 17 | 1.039329 / 0.000686 / N/A | 1.097217 / 0.000525 / N/A | -0.057887 / 0.000161 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 18 | 0.086045 / 0.00013 / N/A | 0.140266 / 0.000456 / N/A | -0.054221 / -0.000326 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 19 | 2.050559 / 0.003625 / N/A | 2.241978 / 0.001947 / N/A | -0.19142 / 0.001677 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 20 | 0.110229 / 0.007059 / N/A | 0.077987 / 0.007305 / N/A | 0.032241 / -0.000246 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 21 | 0.172219 / 0.000129 / N/A | 0.145572 / 0.000646 / N/A | 0.026647 / -0.000517 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 22 | 0.191989 / 0.000216 / N/A | 0.117458 / 0.000693 / N/A | 0.074531 / -0.000477 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 23 | 0.105856 / 0.005392 / N/A | 0.122177 / 0.006002 / N/A | -0.016321 / -0.00061 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |
| 24 | 0.204658 / 0.005927 / N/A | 0.20469 / 0.00355 / N/A | -0.000032 / 0.002377 / N/A | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} | {"abnormal_whitespace": null, "fragments": null, "overflow": null, "visible_overlap": null} |

Detailed page evidence: [project pages](../project/final/page_scores_detailed.md), [baseline pages](../baseline/final/page_scores_detailed.md), and [paired CSV](page_paired_items.csv). Deterministic defect census remains diagnostic-only.

## Same-seam MQM v2

### chain-257dae8de5c4e4f9e2b2168868affef74a12d5e46ec300834302d7bbb614001a / column

Source refs: p3#3 → p3#4

完整原文：

> When retired Navy corpsman Jason Danley finished his tours of Iraq and Afghanistan, “It was really hard to find where I fit because it was almost like I didn’t relate to anybody anymore,” he remembered. “It made it very, very isolating. I just kind of combusted into myself.” Diagnosed with post-traumatic stress disorder (PTSD) and traumatic brain injury (TBI), he participated in music therapy as part of his treatment at Naval Medical Center San Diego, which not only helped him begin to process his painful experiences and rebuild his relationships, but revived a love of music that had become buried beneath the demands of military service, fatherhood, and marriage.

project 完整拼接译文：

> 当退役海军军医杰森·丹利完成在伊拉克和阿富汗的服役时，他回忆道：“我真的很难找到自己的位置，因为我几乎无法再与任何人产生共鸣。”他说：“这让我感到非常孤立。我就像是自我爆炸了一样。”他被诊断为创伤后应激障碍（PTSD）和创伤性脑损伤（TBI），在圣地亚哥海军医疗中心接受治疗期间，他参与了音乐疗法，这不仅帮助他开始处理痛苦的经历和重建人际关系，还唤醒了他对音乐的热爱，这种热爱在军旅生活、为人父和婚姻的压力下几乎被埋没。

baseline 完整拼接译文：

> 当退役海军军医杰森·丹利完成在伊拉克和阿富汗的任务时，他回忆道：“我真的很难找到自己的位置，因为我几乎不再与任何人有联系了。”他说：“这让我感到非常孤立。我就像是自我爆炸了一样。”他被诊断为创伤后应激障碍（PTSD）和创伤性脑损伤，在经历了创伤性脑损伤（TBI）后，他在圣地亚哥海军医疗中心接受音乐治疗作为治疗的一部分，这不仅帮助他开始处理痛苦的经历和重建人际关系，还唤醒了他对音乐的热爱，这种热爱在军队服役、为人父和婚姻的压力下被埋没了。

Scores — adequacy: project=4, baseline=2 / fluency: project=3, baseline=2 / coherence: project=4, baseline=3 / penalty: project=1, baseline=6 / omission: project=False, baseline=False / duplication: project=False, baseline=True / boundary_break: project=False, baseline=False.

Project errors: fluency/style/minor: “我就像是自我爆炸了一样”直译感较强，在中文中不够自然；“完成在伊拉克和阿富汗的服役”也略显生硬。

Baseline errors: accuracy/duplication/major: “在经历了创伤性脑损伤（TBI）后”重复了前文已表达的TBI诊断，并额外添加了“经历TBI之后”的时间关系，改变了原文仅说明诊断情况的含义。; fluency/style/minor: “我就像是自我爆炸了一样”是对“combusted into myself”的生硬直译，在中文中不自然，也未准确表达把自己封闭起来或内向崩溃的含义。

### chain-0b0923bd56360e9c323b46c50d901c41aa49eeffc722b9db2e2c0f7f7d8d49c9 / column

Source refs: p4#3 → p4#4

完整原文：

> But what happens after clinical treatment? Christina went into overdrive to fill her husband’s evenings and weekends with positive activities— everything from salsa to surf therapy. “I had to dig for it,” she said. “It wasn’t readily available for people that really needed it.”

project 完整拼接译文：

> 但临床治疗后会发生什么呢？克里斯蒂娜全力以赴地为她丈夫的晚上和周末安排积极的活动——从萨尔萨舞到冲浪疗法应有尽有。她说：“我不得不努力寻找这些活动。对于真正需要的人来说，这些活动并不容易获得。”

baseline 完整拼接译文：

> 但是临床治疗后会发生什么呢？克里斯蒂娜全力以赴地为她丈夫的晚上和周末安排积极的活动——从萨尔萨舞到冲浪疗法，"我必须去挖掘它，"她说。"这对真正需要的人来说并不容易获得。"

Scores — adequacy: project=4, baseline=3 / fluency: project=3, baseline=2 / coherence: project=4, baseline=2 / penalty: project=1, baseline=6 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=True.

Project errors: fluency/style/minor: “为她丈夫的晚上和周末安排积极的活动”基本可理解，但“丈夫的晚上”表达略显生硬，更自然的说法是“安排活动，让丈夫充实地度过晚间和周末”。

Baseline errors: seam/attachment/major: The source sentence ends after “surf therapy,” but the translation uses a comma and immediately opens the following quotation, incorrectly joining the activity list to Christina’s statement.; accuracy/fluency/minor: “我必须去挖掘它” is a literal and awkward rendering of “I had to dig for it”; the pronoun “它” also leaves the intended resource or activities unclear.

### chain-2fdc629098b368a5549ad774712af197e48445ad1aaf933d2d06a399b54bbbed / column

Source refs: p5#7 → p5#8

完整原文：

> The inaugural pop-up café was held in November at the Oceanside Library, and featured a drum circle, art-making activities for children and adults, and information about the six participating arts organizations, all of which were in attendance. Patients from the Creative Forces music therapy program at the Intrepid Spirit Center at Camp Pendleton and veterans of the Semper Sound Band came together to perform, and many of them shared stories about their personal journey with the audience.

project 完整拼接译文：

> 首届快闪咖啡馆于11月在海滨图书馆举行，活动包括鼓圈、儿童和成人的艺术创作活动，以及六个参与艺术组织的信息，所有组织均出席。来自彭德尔顿营无畏精神中心的“创意力量”音乐治疗项目的患者和恒久之声乐队的退伍军人齐聚一堂进行表演，许多人还与观众分享了他们个人旅程的故事。

baseline 完整拼接译文：

> 首个快闪咖啡馆于11月在海滨图书馆举行，活动包括鼓圈、儿童和成人的艺术创作活动，以及关于六个参与艺术组织的信息，所有组织均出席。来自彭德尔顿营地的创意力量音乐治疗项目的患者和恒久之声乐队的退伍军人聚集在一起表演，许多人与观众分享了他们个人旅程的故事。

Scores — adequacy: project=4, baseline=3 / fluency: project=4, baseline=4 / coherence: project=4, baseline=4 / penalty: project=0, baseline=1 / omission: project=False, baseline=True / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: none

Baseline errors: accuracy/omission/minor: “Intrepid Spirit Center” is omitted from the description of the Creative Forces music therapy program’s location.

### chain-d7eee1f105d83605302706302bf8a96ab7992de655d20ab2ae2f8ca0a5f91f6a / column

Source refs: p6#2 → p6#3

完整原文：

> For Creative Forces music therapist Rebecca Vaudreuil, Tourtelot’s experience is indicative of why the cafés are such a critical step in the clinic-to-community continuum. “With traumatic brain injury and post-traumatic stress, there’s a lot of guilt and shame,” said Vaudreuil, who previously worked at the Intrepid Spirit Center at Camp Pendleton, and was instrumental in developing the Community Connections project. But through performance, “it no longer consumes their identity. It’s no longer a secret. You don’t have to be ashamed of it. Audiences are supportive of what the service members are presenting to them through creative expression of their stories.”

project 完整拼接译文：

> 对于“创意力量”计划的音乐治疗师丽贝卡·沃德鲁伊尔来说，Tourtelot的经历表明了这些咖啡馆在临床到社区连续服务体系中为何如此重要。沃德鲁伊尔曾在彭德尔顿营的无畏精神中心工作，并在开发“社区联结”项目中发挥了重要作用。她说：“对于创伤性脑损伤和创伤后应激障碍，很多人会感到内疚和羞愧。但通过表演，这些不再吞噬他们的身份。这不再是一个秘密。你不必为此感到羞愧。观众支持服务成员通过创意表达他们的故事。”

baseline 完整拼接译文：

> 对于“创意力量”计划的音乐治疗师丽贝卡·沃德鲁，图尔特洛特的经历表明，咖啡馆在临床到社区连续服务体系中是一个至关重要的步骤。沃德鲁曾在彭德尔顿营地的勇气精神中心工作，她说：“对于创伤性脑损伤和创伤后应激障碍，存在很多内疚和羞愧。”她在开发“社区联结”项目中发挥了重要作用。但通过表演，“这不再消耗他们的身份。这不再是一个秘密。你不必为此感到羞愧。观众支持服务成员通过创意表达他们的故事。”

Scores — adequacy: project=3, baseline=3 / fluency: project=3, baseline=3 / coherence: project=4, baseline=4 / penalty: project=1, baseline=1 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: accuracy/fluency/minor: “这些不再吞噬他们的身份”将英文单数的“it”译为“这些”，且“吞噬身份”搭配生硬，未准确传达创伤经历不再定义或占据他们身份的含义。

Baseline errors: accuracy/fluency/minor: “这不再消耗他们的身份” is understandable but uses an unnatural and semantically awkward collocation; the source means that the trauma no longer consumes or defines their identity.

### chain-cee67ed82f1902147461cbbf88523769893ad8e6d89ac63126d1f0af21fb27c5 / column

Source refs: p8#3 → p8#4

完整原文：

> Mathis had traveled to the U.S. Virgin Islands, as well as Puerto Rico, to facilitate the National Endowment for the Arts’ relief efforts following the devastating storms. It was part of the Arts Endowment’s long history of responding to natural and man-made disasters, and using the arts to promote healing following community trauma. After the 1995 Oklahoma City bombing, for example, the National Endowment for the Arts led design charrettes to create a memorial honoring the 168 men, women, and children who died in the attack. Following Hurricanes Katrina, Rita, and Wilma in 2005, the Arts Endowment invested $700,000 in support for the Gulf Coast’s emotional and physical recovery. And in 2017, the agency awarded emergency funding to the state arts agencies in Florida and Texas to re-grant to artists and organizations affected by Hurricanes Harvey and Irma. The NEA also sits on the steering committees of coalitions that help arts agencies both prepare for and respond to emergencies, including the National Coalition for Arts Preparedness and Emergency Response (NCAPER) and the Heritage Emergency National Task Force (HENTF).

project 完整拼接译文：

> 马蒂斯曾前往美属维尔京群岛和波多黎各，协助美国国家艺术基金会在毁灭性风暴后的救援工作。这是艺术基金会长期以来应对自然和人为灾害的历史的一部分，并利用艺术促进社区创伤后的康复。例如，在1995年俄克拉荷马城爆炸案后，美国国家艺术基金会主导了设计研讨会，以创建一个纪念碑，纪念在袭击中遇难的168名男女和儿童。在2005年哈维飓风、丽塔飓风和威尔玛飓风之后，艺术基金会投资了70万美元，以支持墨西哥湾沿岸的情感和身体恢复。而在2017年，该机构向佛罗里达州和德克萨斯州的州艺术机构提供了紧急资金，以重新拨款给受到哈维飓风和艾尔玛飓风影响的艺术家和组织。国家艺术基金会还参与了帮助艺术机构准备和应对紧急情况的联盟的指导委员会，包括全国艺术备灾与应急响应联盟（NCAPER）和国家遗产应急工作组（HENTF）。

baseline 完整拼接译文：

> 马蒂斯曾前往美属维尔京群岛和波多黎各，以促进美国国家艺术基金会在毁灭性风暴后的救援工作。这是美国国家艺术基金会在应对自然和人为灾害方面的悠久历史的一部分，并利用艺术促进社区创伤后的疗愈。例如，在1995年俄克拉荷马城爆炸事件后，美国国家艺术基金会主导了设计研讨会，以创建一个纪念碑，纪念在袭击中遇难的168名男女和儿童。在2005年卡特里娜、丽塔和威尔玛飓风之后，美国国家艺术基金会投资了70万美元，以支持墨西哥湾沿岸的情感和身体恢复。而在2017年，该机构向佛罗里达州和德克萨斯州的州艺术机构提供了紧急资金。向受到哈维和厄玛飓风影响的艺术家和组织重新拨款。国家遗产应急工作组还参与了帮助艺术机构为应对紧急情况做好准备和响应的联盟的指导委员会，包括全国艺术备灾与应急响应联盟（NCAPER）和国家遗产应急工作组（HENTF）。

Scores — adequacy: project=4, baseline=2 / fluency: project=3, baseline=2 / coherence: project=4, baseline=2 / penalty: project=1, baseline=10 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=True.

Project errors: fluency/style/minor: “艺术基金会长期以来应对自然和人为灾害的历史的一部分，并利用艺术促进社区创伤后的康复” and “情感和身体恢复” are understandable but awkwardly phrased in Chinese.

Baseline errors: seam/attachment/major: “而在2017年，该机构向佛罗里达州和德克萨斯州的州艺术机构提供了紧急资金。向受到哈维和厄玛飓风影响的艺术家和组织重新拨款。”将一个完整句子错误地切成句号后的残句，破坏了“提供资金以转拨给……”的句法连接。; accuracy/role/major: 原文中坐在联盟指导委员会上的主语是NEA；译文却将主语译成“国家遗产应急工作组”，错误改变了语义角色。

### chain-5b61c9f8fababd00f6d52830567454b6787821946ee810f6c961ce0f62e22c54 / page

Source refs: p10#5 → p11#4

完整原文：

> The mural’s creation is already underway, and depicts the Cataño that was—a beautiful area filled with mangroves. A girl, representing leads to generating the image is fundamental to the healing process. It is in this discussion that we m a k e s e n s e o f o u r experiences,” she said. “Healing is about not denying the situations we’re in and forgetting them, but turning them into stories of what we are able to do and what we can overcome.”

project 完整拼接译文：

> 壁画的创作已经开始，描绘的是曾经的卡塔尼奥——一个被红树林环绕的美丽地区。一位女孩，代表着生成图像的过程，这对治愈过程至关重要。她说：“在这个讨论中，我们能够理解我们的经历。治愈并不是否认我们所处的情况和忘记它们，而是将它们转化为我们能够做的事情和我们能够克服的故事。”

baseline 完整拼接译文：

> 壁画的创作已经开始，描绘了曾经的Cataño——一个充满红树林的美丽地区。一位女孩，代表着对于生成图像至关重要，属于疗愈过程的一部分。在这个讨论中，我们能够理解我们的经历，”她说。“疗愈并不是否认我们所处的情况或忘记它们，而是将它们转化为我们能够做的事情和我们能够克服的故事。”

Scores — adequacy: project=2, baseline=2 / fluency: project=3, baseline=2 / coherence: project=3, baseline=3 / penalty: project=10, baseline=5 / omission: project=True, baseline=True / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: accuracy/omission/major: The phrase about the girl and generating the image is mistranslated: “leads to generating the image” is omitted and replaced with the different claim that the girl represents the image-generation process.; accuracy/attachment/major: “stories of what we are able to do and what we can overcome” is rendered as “我们能够做的事情和我们能够克服的故事,” which incorrectly makes “故事” modify only the second item and distorts the intended meaning.

Baseline errors: accuracy/omission/major: The second sentence is malformed and weakens or misrepresents the relation in “A girl, representing leads to generating the image is fundamental to the healing process”; “leads to” is not clearly translated, and “is fundamental” is reduced to merely being “a part” of the healing process.

### chain-e9df4006e7543f7a50df338d87ac80b8a848e8c530b2ac37874e2dcaa800d71a / page

Source refs: p13#22 → p14#1

完整原文：

> Suzi Anderson, programs manager for Clackamas County Arts Alliance and an Ask the Question organizer, recalls the group’s first encounter with Jane. “At the beginning of the program, we had a meet-and-greet with the artists and participants, and she was so physically uncomfortable even being in the space with everyone,” Anderson said, noting that Jane suffered from intense anxiety and was unable to work.

project 完整拼接译文：

> 苏茜·安德森，克拉克默斯县艺术联盟的项目经理以及“问出那个问题”的组织者，回忆起该小组与简的第一次接触。“在项目开始时，我们与艺术家和参与者进行了见面会，她在与大家同处一室时感到非常不适，”安德森说，并指出简遭受着强烈的焦虑，无法工作。

baseline 完整拼接译文：

> 克拉克默斯县艺术联盟的项目经理苏茜·安德森（Suzi Anderson）和“问出那个问题”的组织者回忆起该小组与简（Jane）的第一次接触。“在项目开始时，我们与艺术家和参与者进行了见面会，她在与大家同处一室时感到非常不适，”安德森说，并指出简遭受严重的焦虑，无法工作。

Scores — adequacy: project=4, baseline=4 / fluency: project=3, baseline=4 / coherence: project=4, baseline=4 / penalty: project=1, baseline=0 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: fluency/style/minor: “遭受着强烈的焦虑”可以理解，但中文表达略显生硬，更自然的说法是“深受强烈焦虑困扰”。

Baseline errors: none

### chain-0a2c12f301122f78d1b583a00ed1cd9d21ca6b5b480c4cdbe7cc71002f89c379 / page

Source refs: p14#4 → p15#2

完整原文：

> Anderson described how Jane was even the very first to respond when a local media partner requested participant volunteers for a television interview. “She said that she’d love to talk and did an amazing job,” said Anderson. “They filmed her positive,” said Anderson. “People have told us that it’s an amazing way to capture people’s stories, that it sends the message that we are all in this together. Those portraits look just like the rest of us. These survivors, these people, are our people, and talking about suicide is a conversation that we, as a community, can have.”

project 完整拼接译文：

> 安德森描述了简是如何在当地媒体合作伙伴请求参与者志愿者进行电视采访时，第一时间作出回应的。“她说她很乐意谈谈，并且表现得非常出色，”安德森说。“他们拍摄了她积极的一面，”安德森说。“人们告诉我们，这是一种捕捉人们故事的绝妙方式，传达出我们都是一体的这个信息。这些肖像看起来就像我们其他人一样。这些幸存者，这些人，都是我们的人，谈论自杀是我们作为一个社区可以进行的对话。”

baseline 完整拼接译文：

> 安德森描述了简是如何在当地媒体合作伙伴请求参与者志愿者进行电视采访时，第一时间作出回应的。“她说她很乐意谈谈，并且表现得非常出色，”安德森说。“他们在她的肖像前拍摄了她，积极的，”安德森说。“人们告诉我们，这是一种捕捉人们故事的惊人方式，它传达了我们都是一体的这个信息。这些肖像看起来就像我们其他人。这些幸存者，这些人，都是我们的人，谈论自杀是我们作为一个社区可以进行的对话。”

Scores — adequacy: project=3, baseline=2 / fluency: project=3, baseline=2 / coherence: project=4, baseline=2 / penalty: project=2, baseline=5 / omission: project=True, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=True.

Project errors: accuracy/omission/minor: “第一时间作出回应” means she responded promptly, but it does not clearly preserve that Jane was the very first person to respond.; fluency/style/minor: “参与者志愿者” and “我们都是一体的这个信息” are understandable but somewhat awkward Chinese phrasing.

Baseline errors: accuracy/seam-attachment/major: “They filmed her positive” is mistranslated as “他们在她的肖像前拍摄了她，积极的,” which introduces an unsupported portrait setting and leaves “积极的” grammatically unattached; the filming description is therefore semantically and syntactically broken.

### chain-a47d7d2949be642bb824fa9a5a2ecb33d3115537a97cf38085ac8d2c088f7a2b / column

Source refs: p14#2 → p14#3

完整原文：

> Through the course of creating the Ask the Question exhibition however, organizers witnessed a remarkable evolution. “When we opened the exhibit in September, she was there with a lovely haircut, a beautiful neon pink dress, and she was glowing,” said Danielsen. “She told us that there was something so special to her about sharing her story, and feeling that her experience could help others in need. It gave her courage to believe that such a scary experience in her life—her attempt at suicide—could have a different purpose. The program helped her find a voice that she didn’t know existed.”

project 完整拼接译文：

> 然而，在创建“问出那个问题”展览的过程中，组织者目睹了一种显著的演变。丹尼尔森说：“当我们在九月开幕时，她以一头漂亮的发型和一条美丽的霓虹粉色裙子出现在那里，光彩照人。”“她告诉我们，分享她的故事对她来说有着特别的意义，感觉她的经历能够帮助有需要的人。这让她有勇气相信，生活中这样一个可怕的经历——她的自杀尝试——可以有不同的目的。这个项目帮助她找到了一个她不知道自己拥有的声音。”

baseline 完整拼接译文：

> 然而，在创建“问出那个问题”展览的过程中，组织者见证了一个显著的演变。丹尼尔森说：“当我们在九月份开放展览时，她以一头漂亮的发型、华丽的霓虹粉色裙子出现，光彩照人。”她告诉我们，她分享自己的故事对她来说是如此特别，感觉她的经历能够帮助有需要的人。这让她有勇气相信，生活中如此可怕的经历——她的自杀尝试——可以有不同的意义。这个项目帮助她找到了一个她不知道存在的声音。”

Scores — adequacy: project=4, baseline=3 / fluency: project=3, baseline=3 / coherence: project=4, baseline=2 / penalty: project=1, baseline=5 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=True.

Project errors: fluency/style/minor: “一头漂亮的发型”搭配略显生硬；“找到了一个她不知道自己拥有的声音”也稍显直译，但不影响理解。

Baseline errors: seam/attachment/major: The quotation is incorrectly closed after the first sentence. “她告诉我们……” and the following sentences belong inside Danielsen’s quotation, but the translation places them outside it and leaves a dangling closing quotation mark at the end, creating an attribution and quotation-boundary discontinuity.

### chain-60c7c6b8065abaa82becb26ae3c287991d18b8f2a4cd2e7db29e6bb54559d13d / column

Source refs: p17#5 → p17#6

完整原文：

> Dr. Mark VandeBraak, a music therapist and thanatologist at Avera Behavioral Health Center who works with Music as Medicine, agreed, noting that the program “can brighten the mood,” as he described it. “It can add a different dimension of the day, something to look forward to, something to provide hope, and something to instill confidence.”

project 完整拼接译文：

> 马克·范德布拉克博士是阿维拉行为健康中心的音乐治疗师和死亡学家，他参与了“音乐即良药”项目，他同意这一观点，并指出该项目“可以提升情绪”，正如他所描述的那样。“它可以为一天增添不同的维度，带来期待，提供希望，并培养信心。”

baseline 完整拼接译文：

> 马克·范德布拉克博士是阿维拉行为健康中心的音乐治疗师和死亡学家，他与“音乐即良药”合作。他同意这一观点，并指出该项目“可以改善情绪”，正如他所描述的那样。“它可以为一天增添不同的维度，提供期待的事物，带来希望，并增强信心。”

Scores — adequacy: project=4, baseline=4 / fluency: project=4, baseline=3 / coherence: project=4, baseline=4 / penalty: project=0, baseline=1 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: none

Baseline errors: fluency/style/minor: “提供期待的事物” is understandable but awkward and does not naturally express “something to look forward to.”

### chain-2bbdc953fbc4b766ffd1abe7d02ca401e8f9d13f69130429e764829cee423115 / column

Source refs: p17#3 → p17#4

完整原文：

> “Having the opportunity to help people through a difficult time is something that we really pride ourselves on,” said Kristy Kayser, the SDSO community engagement manager. Kayser said musicians frequently hear from healthcare staff about patients who haven’t left their room in weeks, but get up from their beds because they heard music and wanted to see the performance. For bed-bound hospice p a t i e n t s , e v e n j u s t hearing music drifting to their rooms from the lobby can provide a momentary escape from their circumstances. “It’s about making people feel like they are a part of something,” she said.

project 完整拼接译文：

> “能够在困难时期帮助他人是我们非常自豪的事情，”南达科他交响乐团的社区参与经理克里斯蒂·凯瑟说道。凯瑟表示，音乐家们经常听到医疗工作人员提到一些患者已经好几周没有离开他们的房间，但因为听到了音乐而起床，想要观看表演。对于卧床不起的临终关怀患者来说，甚至仅仅是听到从大堂传来的音乐，也能让他们暂时逃离当前的境况。她说：“这就是让人们感到自己是某个事物的一部分。”

baseline 完整拼接译文：

> “能够在困难时期帮助人们是我们非常自豪的事情，”SDSO社区参与经理Kristy Kayser说道。Kayser表示音乐家们经常听到医疗工作人员提到一些患者已经好几周没有离开过房间，但因为听到了音乐而起床想要观看演出。对于卧床的临终关怀患者来说，甚至仅仅是听到从大堂飘来的音乐，也能让他们暂时逃离当前的境况。“这就是让人们感受到他们是某个事物的一部分，”她说。

Scores — adequacy: project=4, baseline=3 / fluency: project=3, baseline=3 / coherence: project=4, baseline=4 / penalty: project=1, baseline=2 / omission: project=False, baseline=True / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: fluency/style/minor: “某个事物的一部分” is a somewhat literal and unnatural rendering of “a part of something”; “某个集体的一部分” or similar would be more idiomatic.

Baseline errors: accuracy/omission/minor: “Having the opportunity” is rendered as “能够,” which conveys ability but omits the explicit idea of having an opportunity.; fluency/style/minor: “他们是某个事物的一部分” is understandable but overly literal and unnatural for “they are a part of something.”

### chain-a2dfe7b1673ed9bb3308adfae222146bbbfe278e487bd4b708dc031bea48e6eb / page

Source refs: p20#8 → p21#2

完整原文：

> The current Shakespeare in the Streets project, built around As You Like It, tackles the urban and rural divide, which Ridgely believes is “one of, if not the most urgent issue facing the country today.” He further believes that arts organizations may have inadvertently exacerbated this tension between urban communities and rural ones. “It’s so easy for us as arts organizations to be so city- centric; that’s where the resources are,” he said. “It leaves out an enormous number of people who don’t have easy physical access to {v1}urban areas.{v2}”

project 完整拼接译文：

> 当前的“街头莎士比亚”项目围绕《皆大欢喜》展开，探讨了城市与乡村之间的鸿沟，里杰利认为这是“当今国家面临的最紧迫问题之一，甚至可能是最紧迫的问题。”他进一步认为，艺术组织可能无意中加剧了城市社区与乡村社区之间的紧张关系。“作为艺术组织，我们很容易变得以城市为中心；资源都集中在那里，”他说。“这使得大量没有便捷物理通道的人被排除在外，无法接触到{v1}城市地区。{v2}”

baseline 完整拼接译文：

> 当前的“街头莎士比亚”项目围绕着<style id='1'>《皆大欢喜》</style>展开，旨在解决城市与乡村之间的分歧，Ridgely认为这是“当今国家面临的最紧迫问题之一，甚至可能是最紧迫的问题。”他进一步认为，艺术组织可能无意中加剧了城市社区与乡村社区之间的紧张关系。“作为艺术组织，我们很容易变得以城市为中心；资源都在那里，”他说。“这使得大量没有便捷物理通道的人被排除在外，{v1}城市地区。{v2}”

Scores — adequacy: project=3, baseline=2 / fluency: project=3, baseline=2 / coherence: project=4, baseline=2 / penalty: project=1, baseline=5 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=True.

Project errors: accuracy/wording/minor: “没有便捷物理通道的人”直译为缺少物理通道的人，表达不自然且未准确传达“难以实际到达城市地区”的含义。

Baseline errors: seam/attachment/major: The final phrase is malformed: “没有便捷物理通道的人被排除在外，城市地区” leaves “城市地区” unattached, failing to express that people lack easy physical access to urban areas.

### chain-11095848ce6be16ea04f7eb6805587030ebe593a05bdc3af55bd167cfbdda8b1 / column

Source refs: p20#4 → p20#5

完整原文：

> Each Shakespeare in the Streets project is built on a series of relationships. Once Shakespeare Festival St. Louis has identified the neighborhood in which the company wants to work, they build a relationship with a partnering organization in that location. For past projects, partners have included mayors’ offices, libraries, and a number of community nonprofits. Then, with the help of the project partner, a team of artists put together by Shakespeare Festival deploys to the chosen neighborhood over the course of 12 to 18 months, and fosters connections with community members through interviews, story circles, workshops, and other relationship-building activities.

project 完整拼接译文：

> 每个“街头莎士比亚”项目都是建立在一系列关系之上的。一旦圣路易斯莎士比亚戏剧节确定了公司希望工作的社区，他们便会与该地区的合作组织建立关系。在过去的项目中，合作伙伴包括市长办公室、图书馆以及一些社区非营利组织。然后，在项目合作伙伴的帮助下，由圣路易斯莎士比亚戏剧节组建的一支艺术家团队将在12到18个月的时间内前往选定的社区，通过访谈、故事圈、工作坊和其他建立关系的活动与社区成员建立联系。

baseline 完整拼接译文：

> 每个“街头莎士比亚”项目都是建立在一系列关系之上的。一旦圣路易斯莎士比亚戏剧节确定了公司希望开展工作的社区，他们便与该地区的合作组织建立关系。在过去的项目中，合作伙伴包括市长办公室、图书馆以及许多社区非营利组织。然后，在项目合作伙伴的帮助下，由圣路易斯莎士比亚戏剧节组建的艺术家团队将在12到18个月的时间内前往选定的社区，通过访谈、故事圈、工作坊和其他建立关系的活动与社区成员建立联系。

Scores — adequacy: project=4, baseline=4 / fluency: project=4, baseline=4 / coherence: project=4, baseline=4 / penalty: project=0, baseline=0 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: none

Baseline errors: none

### chain-03064cfdadb201d93a832312a1b969565ac95b576cd78b234f6078bc17ab5118 / page

Source refs: p21#7 → p22#1

完整原文：

> There are many stark differences between the two populations. For example, Normandy has for a long time been a predominantly African-American community, while Brussels is populated by the descendants of German settlers. Brussels has only one high school serving four communities, and the school’s enrollment hovers around 80 students. Normandy High School, on the other hand, serves 24 St. Louis communities, with an enrollment of nearly 500 students. While Normandy High has a dedicated drama teacher and a thriving fine arts department, Brussels High has no tradition of theater activities.

project 完整拼接译文：

> 这两个社区之间存在许多明显的差异。例如，诺曼底长期以来一直是一个以非裔美国人为主的社区，而布鲁塞尔则是德国移民的后裔所居住的地方。布鲁塞尔只有一所高中，服务于四个社区，学校的注册人数大约在80名学生左右。另一方面，诺曼底高中服务于24个圣路易斯社区，注册人数接近500名学生。虽然诺曼底高中有一位专职戏剧老师和一个蓬勃发展的美术部门，但布鲁塞尔高中没有戏剧活动的传统。

baseline 完整拼接译文：

> <style id='1'>这两个群体之间存在许多明显的差异。</style>例如，诺曼底长期以来一直是一个以非裔美国人为主的社区，而布鲁塞尔则是德国移民的后裔所居住。布鲁塞尔只有一所高中为四个社区服务，学校的注册人数徘徊在大约80名学生。另一方面，诺曼底高中服务于24个圣路易斯社区，注册人数接近500名学生。虽然诺曼底高中有一位专职戏剧老师和一个蓬勃发展的美术部门，但布鲁塞尔高中没有戏剧活动的传统。

Scores — adequacy: project=4, baseline=4 / fluency: project=4, baseline=3 / coherence: project=4, baseline=4 / penalty: project=0, baseline=1 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: none

Baseline errors: fluency/style/minor: The visible <style id='1'> markup is extraneous, and phrases such as “德国移民的后裔所居住” and “注册人数徘徊在大约80名学生” are mildly unnatural in Chinese.

### chain-eb1d23f68c9d8b04778b054b61c8c292f904037c22d504551c8e5c2ba7c4122a / column

Source refs: p22#3 → p22#4

完整原文：

> “What feels painful and what feels like a wound to any person is that feeling of invisibility, of not being seen, of not being understood,” said Ridgely. “The sense of isolation or alienation is as true in Brussels, Illinois, as it is in Normandy, St. Louis, {v1}which is something{v2}we would never know if we weren’t doing the work of going to those communities and getting to know those people.”

project 完整拼接译文：

> 里杰利说：“对任何人来说，痛苦和伤口的感觉就是那种无形感、被忽视的感觉、以及不被理解的感觉。孤立或疏离的感觉在布鲁塞尔、伊利诺伊州和诺曼底、圣路易斯都是如此，{v1}这正是{v2}如果我们不去那些社区，了解那些人，我们永远不会知道的事情。”

baseline 完整拼接译文：

> “对任何人来说，痛苦和伤口的感觉就是那种无形的感觉，没有被看见，没有被理解，”Ridgely说。“孤立或疏离的感觉在布鲁塞尔、伊利诺伊州和诺曼底、圣路易斯都是如此，{v1}这正是{v2}如果我们不去那些社区，了解那些人，我们永远不会知道的事情。”

Scores — adequacy: project=3, baseline=3 / fluency: project=2, baseline=2 / coherence: project=3, baseline=4 / penalty: project=7, baseline=2 / omission: project=True, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: accuracy/wording/minor: “痛苦和伤口的感觉”不自然地改写了“what feels painful and what feels like a wound”，且“被忽视”更接近“being ignored”而非“being seen”的缺失。; fluency/syntax/major: “这正是如果我们不去那些社区，了解那些人，我们永远不会知道的事情”条件句结构生硬，中文衔接不自然。; accuracy/omission/minor: “doing the work of”所强调的主动投入和努力在译文中被弱化为“去……了解”。

Baseline errors: accuracy/fluency/minor: “痛苦和伤口的感觉”不自然地对应“what feels painful and what feels like a wound”，且“无形的感觉”对“feeling of invisibility”的表达不够准确。; fluency/style/minor: “这正是如果我们不去那些社区，了解那些人，我们永远不会知道的事情”语序和句式生硬，虽可理解但不符合自然中文表达。

### chain-7bdc6c860676fc978e143641be404fc18259d0ff4c233a23f43bdc525cd31385 / page

Source refs: p22#5 → p23#1

完整原文：

> In this version of the project, Shakespeare Festival teaching artists are working with students in both locations on an opt-in, in-school basis. As it’s still early in the process, the students haven’t yet been introduced to As You Like It. They have, however, been engaging in guided activities and writing prompts that mirror the action of the play with questions such as, “Have you ever had a crush? Have you ever run away from something?”

project 完整拼接译文：

> 在这个项目的版本中，莎士比亚节的教学艺术家正在两个地点与学生进行自愿的校内合作。由于这一过程仍处于早期阶段，学生们尚未接触《皆大欢喜》。然而，他们参与了与剧本情节相呼应的引导活动和写作提示，提出了诸如“你有没有过暗恋？你有没有逃避过什么？”这样的问题。

baseline 完整拼接译文：

> 在这个项目的版本中，莎士比亚节的教学艺术家正在两个地点与学生进行自愿的校内合作。由于这一过程仍处于早期阶段，学生们尚未接触《皆大欢喜》。然而，他们已经参与了引导性的活动和写作提示，这些活动与剧本的情节相呼应，提出了诸如“你有没有过暗恋？你有没有逃避过什么？”这样的问题。

Scores — adequacy: project=2, baseline=3 / fluency: project=4, baseline=3 / coherence: project=3, baseline=4 / penalty: project=6, baseline=1 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=True, baseline=False.

Project errors: seam/attachment/major: “提出了诸如……这样的问题” makes the students the ones asking the questions, whereas the source presents these as questions contained in the guided activities and writing prompts.; accuracy/tense/minor: “参与了” expresses completed participation and weakens the source's ongoing “have been engaging” meaning.

Baseline errors: accuracy/fluency/minor: “自愿的校内合作” slightly misframes the opt-in arrangement as the collaboration itself being voluntary, rather than students opting in to participate; the phrasing is also mildly awkward.

### chain-9756deab099cfad427514ec31b973c5f1b22acb62cb22723b61e80a284a848b5 / column

Source refs: p23#3 → p23#4

完整原文：

> Over the summer, the playwright will take on alchemizing the community stories with the text of As You Like It before passing it on to a production team and cast made up of both Shakespeare Festival staff and members of the Normandy and Brussels communities.

project 完整拼接译文：

> 在夏季，这位剧作家将把社区故事与《皆大欢喜》的文本结合起来，然后交给一个由莎士比亚节的工作人员以及诺曼底和布鲁塞尔社区成员组成的制作团队和演员。

baseline 完整拼接译文：

> 在夏季，这位剧作家将把社区故事与《皆大欢喜》的文本结合起来，然后传递下去给一个由莎士比亚节工作人员和诺曼底及布鲁塞尔社区成员组成的制作团队和演员阵容。

Scores — adequacy: project=4, baseline=4 / fluency: project=4, baseline=3 / coherence: project=4, baseline=4 / penalty: project=0, baseline=1 / omission: project=False, baseline=False / duplication: project=False, baseline=False / boundary_break: project=False, baseline=False.

Project errors: none

Baseline errors: fluency/style/minor: “传递下去给” is understandable but awkward; “交给” would be more natural in this context.

Detailed MQM files: [project](../project/final/mqm_NEA_detailed.md), [baseline](../baseline/final/mqm_NEA_baseline_detailed.md), and [paired items](mqm_paired_items.csv).

## Human terminology occurrences

| occurrence | source page | source → prescribed | project observed / strict | baseline observed / strict | loader P/B | prompt P/B | raw P/B |
|---|---:|---|---|---|---|---|---|
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0001 | 1 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:0b917ca016f2:occurrence:0001 | 1 | The Healing Power of the Arts → “艺术的疗愈力量” | 艺术的治愈力量 / 0 | 艺术的疗愈力量 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0002 | 2 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 / 0 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0001 | 2 | Arts Endowment → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 艺术基金会 / 0 | 1/1 | 1/1 | 1/0 |
| term:NEA_Arts-whole-en:d8a9e7c42568:occurrence:0001 | 2 | creative arts therapy → 创意艺术疗法 | 创意艺术疗法 / 1 | 创意艺术疗法 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:f2f04b4f97e3:occurrence:0001 | 2 | NEA Arts → 《NEA艺术》 | 《NEA艺术》 / 1 | 《NEA艺术》 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0002 | 2 | Arts Endowment → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0003 | 2 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:99a11fa1a998:occurrence:0001 | 2 | Options for Healing → “疗愈之选” | “疗愈之选” / 1 | 疗愈之选 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0001 | 2 | Creative Forces → “创意力量”计划 | 创意力量 / 0 | 创意力量 / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0001 | 2 | Community Connections → “社区联结”项目 | 社区连接项目 / 0 | “社区联结”项目 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:51137d52942c:occurrence:0001 | 2 | Advancing Recovery → “推进复原” | 推进复原 / 0 | 推进复原 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:388582a33046:occurrence:0001 | 2 | The Arts and Culture in Disaster Relief → “灾害救援中的艺术与文化” | 灾害救援中的艺术与文化 / 0 | 灾害救援中的艺术与文化 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0001 | 2 | Ask the Question → “问出那个问题” | 问出那个问题 / 0 | 问出那个问题 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:69d4aed651f7:occurrence:0001 | 2 | A Public Health and Art Initiative to Help Prevent Suicide → “一项助力预防自杀的公共卫生与艺术倡议” | N/A / 0 | 一项助力预防自杀的公共卫生与艺术倡议 / 0 | 1/1 | 0/1 | 0/0 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0001 | 2 | Music as Medicine → “音乐即良药” | 音乐即良药 / 0 | 音乐即良药 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:99f8b027b987:occurrence:0001 | 2 | The Power of Music in a Healthcare Setting → “医疗环境中的音乐力量” | “医疗环境中的音乐力量” / 1 | “医疗环境中的音乐力量” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:d60648442553:occurrence:0001 | 2 | Only Connect → “唯有联结” | 唯有联结 / 0 | 唯有联结 / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:28fc8d915725:occurrence:0001 | 2 | Bridging the Urban-Rural Divide through Theater → “以戏剧弥合城乡鸿沟” | 以戏剧弥合城乡鸿沟 / 0 | “以戏剧弥合城乡鸿沟” / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:9a09b390bf7b:occurrence:0001 | 2 | National Council on the Arts → 国家艺术委员会 | 国家艺术委员会 / 1 | 国家艺术委员会 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:f2f04b4f97e3:occurrence:0002 | 2 | NEA Arts → 《NEA艺术》 | 国家艺术基金会工作人员 / 0 | 《NEA艺术》 / 1 | 1/1 | 1/1 | 0/1 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0002 | 2 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:2f6d20accccc:occurrence:0001 | 3 | post-traumatic stress disorder → 创伤后应激障碍 | 创伤后应激障碍 / 1 | 创伤后应激障碍 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:771a55e451f3:occurrence:0001 | 3 | traumatic brain injury → 创伤性脑损伤 | 创伤性脑损伤 / 1 | 创伤性脑损伤 / 1 | 1/1 | 0/0 | 0/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0003 | 3 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0002 | 3 | Community Connections → “社区联结”项目 | 社区连接项目 / 0 | “社区联结”项目 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0004 | 4 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺 术基金会 / 0 | 美国国家艺 术基金会 / 0 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0004 | 4 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0005 | 4 | Creative Forces → “创意力量”计划 | 该计划 / 0 | “创意力量”计划 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0001 | 4 | Resounding Joy → 回响之乐 | 回响之乐 / 1 | 回响之乐 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:8272c91aa6f4:occurrence:0001 | 4 | Semper Sound → 恒久之声 | 恒久之声 / 1 | 恒久之声 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0002 | 4 | Resounding Joy → 回响之乐 | 回响之乐 / 1 | 回响之乐 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0003 | 4 | Community Connections → “社区联结”项目 | “社区联结”项目 / 1 | “社区联结”项目 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0006 | 4 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0004 | 4 | Community Connections → “社区联结”项目 | “社区联结”项目 / 1 | “社区联结”项 目 / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0007 | 4 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0003 | 5 | Resounding Joy → 回响之乐 | 回响之乐 / 1 | 回响之乐 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0005 | 5 | Community Connections → “社区联结”项目 | “社区联结”项目 / 1 | “社区联结”项目 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0005 | 5 | National Endowment for the Arts → 美国国家艺术基金会 | 美 国国家艺术基金会 / 0 | 美国国家艺 术基金会 / 0 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0006 | 5 | Community Connections → “社区联结”项目 | “社区联结”项目 / 1 | “社区联结”项目 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:10a95d89d768:occurrence:0004 | 5 | Resounding Joy → 回响之乐 | N/A / 0 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0007 | 5 | Community Connections → “社区联结”项目 | 社区连接 / 0 | 退伍军人社区联 结项目 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0008 | 5 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | 创意力量音乐治疗项目 / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:8272c91aa6f4:occurrence:0002 | 5 | Semper Sound → 恒久之声 | 恒久之声 / 1 | 恒久之声乐队 / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0009 | 6 | Creative Forces → “创意力量”计划 | 创意力量 / 0 | “创意力量”计划 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:7426f43df04c:occurrence:0001 | 6 | clinic-to-community continuum → 临床到社区连续服务体系 | 诊所 与社区的连续性 / 0 | 临床到社区连续服务体系 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:771a55e451f3:occurrence:0002 | 6 | traumatic brain injury → 创伤性脑损伤 | 创伤性脑损伤 / 1 | 创伤性脑损伤 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:1e2cf10fd076:occurrence:0008 | 6 | Community Connections → “社区联结”项目 | “社区联结”项目 / 1 | “社区联结”项目 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0010 | 6 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:388582a33046:occurrence:0002 | 7 | The Arts and Culture in Disaster Relief → “灾害救援中的艺术与文化” | 灾害救援中的艺术与文化 / 0 | 灾害救援中的艺术与文化 / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0011 | 7 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0006 | 8 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0007 | 8 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0003 | 8 | Arts Endowment → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0008 | 8 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0004 | 8 | Arts Endowment → 美国国家艺术基金会 | 艺术基金会 / 0 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:a2112c142aaa:occurrence:0001 | 8 | National Coalition for Arts Preparedness and Emergency Response → 全国艺术备灾与应急响应联盟 | 全国艺术备灾与应急响应联盟 / 1 | 全国艺术备灾与应急响应联盟 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:876b3b6f2e94:occurrence:0001 | 8 | Heritage Emergency National Task Force → 国家遗产应急工作组 | 国家遗产应急工作组 / 1 | 国家遗产应急工作组 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0009 | 8 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:04ce2e8ff86a:occurrence:0001 | 8 | Natural and Cultural Resources Recovery Support Function → 自然与文化资源恢复支持职能 | 自然与文化资源恢复支持职能 / 1 | 自然与文化资源恢复支持职能 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:67bda268728f:occurrence:0001 | 8 | Federal Emergency Management Agency → 联邦紧急事务管理局 | 联邦紧急事务管理局 / 1 | 联邦紧急事务管理局 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0005 | 8 | Arts Endowment → 美国国家艺术基金会 | 艺术基金 / 0 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0010 | 9 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0012 | 9 | Creative Forces → “创意力量”计划 | 创意力量计划 / 0 | “创意力量”计划 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:d8a9e7c42568:occurrence:0002 | 9 | creative arts therapy → 创意艺术疗法 | 创意艺术疗法 / 1 | 创意艺术疗法 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:2f6d20accccc:occurrence:0002 | 9 | post-traumatic stress disorder → 创伤后应激障碍 | 创伤后应激障碍 / 1 | 创伤后应激障碍 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0013 | 9 | Creative Forces → “创意力量”计划 | 创意力量 / 0 | “创意力量”的面具制作项目 / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0006 | 10 | Arts Endowment → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:083f4c3d41e9:occurrence:0001 | 11 | NEA Office of Public Affairs → NEA公共事务办公室 | NEA公共事务 办公室 / 0 | NEA公共事务办公 室 / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:69d4aed651f7:occurrence:0002 | 12 | A Public Health and Art Initiative to Help Prevent Suicide → “一项助力预防自杀的公共卫生与艺术倡议” | 一个公共卫生与艺术倡议，旨在帮 助预防自杀 / 0 | 一项公共卫生与艺术倡议，旨在帮 助预防自杀 / 0 | 1/1 | 0/1 | 0/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0002 | 12 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0003 | 12 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 0/0 | 0/0 |
| term:NEA_Arts-whole-en:66270f4ee5fe:occurrence:0001 | 12 | Clackamas County Arts Alliance → 克拉克默斯县艺术联盟 | 克拉克默斯县艺术联盟 / 1 | 克拉克默斯县艺术联盟 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0011 | 12 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术 基金会 / 0 | 美国国家艺术基金 会 / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0004 | 12 | Ask the Question → “问出那个问题” | 问出那个问题 / 0 | 问出那个问题 / 0 | 1/1 | 0/0 | 0/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0005 | 13 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问 题” / 0 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0006 | 13 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0007 | 13 | Arts Endowment → 美国国家艺术基金会 | 美国国 家艺术基金会 / 0 | 艺术基金会 / 0 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0014 | 13 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”计划 / 1 | 1/1 | 1/1 | 0/1 |
| term:NEA_Arts-whole-en:d8a9e7c42568:occurrence:0003 | 13 | creative arts therapy → 创意艺术疗法 | 创意艺术疗法 / 1 | 创意艺术疗法 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:9b54c9a9b081:occurrence:0001 | 13 | Live Through This → “活着走过” | “活着走过” / 1 | 《活着走过》 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:9b54c9a9b081:occurrence:0002 | 13 | Live Through This → “活着走过” | ‘活着走过’ / 0 | 《活着走过》 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0007 | 13 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0008 | 13 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0009 | 13 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:66270f4ee5fe:occurrence:0002 | 13 | Clackamas County Arts Alliance → 克拉克默斯县艺术联盟 | 克拉克默斯县艺术联盟 / 1 | 克拉克默斯县艺术联盟 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0010 | 13 | Ask the Question → “问出那个问题” | 问出那个问题 / 0 | 问出那个问题 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0011 | 13 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | 问出那个 问题 / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0012 | 14 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0013 | 14 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0014 | 14 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个 问题” / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0015 | 14 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问 题” / 0 | 1/1 | 0/0 | 0/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0016 | 15 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | 问出那个问题 / 0 | 1/1 | 1/1 | 1/0 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0017 | 15 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0018 | 15 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0019 | 15 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b374ee4f7416:occurrence:0020 | 15 | Ask the Question → “问出那个问题” | “问出那个问题” / 1 | “问出那个问题” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0002 | 16 | Music as Medicine → “音乐即良药” | 音乐 即良药 / 0 | “音乐即良药” / 1 | 1/1 | 1/1 | 0/1 |
| term:NEA_Arts-whole-en:99f8b027b987:occurrence:0002 | 16 | The Power of Music in a Healthcare Setting → “医疗环境中的音乐力量” | “医疗环境中的音乐力量” / 1 | “医疗环境中的音乐力量” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b3c4e6dc6446:occurrence:0001 | 16 | South Dakota Symphony Orchestra → 南达科他交响乐团 | 南达科他交响乐团 / 1 | 南达科他交响乐团 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0012 | 16 | National Endowment for the Arts → 美国国家艺术基金会 | 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:92e6781b6fee:occurrence:0001 | 16 | Sound Health → “声音健康”计划 | “声音健康”计 划 / 0 | “声音健康”计划 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b64dcf7ea062:occurrence:0001 | 16 | John F. Kennedy Center for Performing Arts → 约翰·F·肯尼迪表演艺术中心 | 约翰·F·肯尼迪表演艺术中心 / 1 | 约翰·F·肯尼迪表演艺术中心 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:3e6ccce6cb77:occurrence:0001 | 16 | National Institutes of Health → 美国国立卫生研究院 | 美国国立卫生研究院 / 1 | 美国国立卫生研究院 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0008 | 16 | Arts Endowment → 美国国家艺术基金会 | 艺术基金会 / 0 | N/A / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:2c495e7bb93c:occurrence:0015 | 16 | Creative Forces → “创意力量”计划 | “创意力量”计划 / 1 | “创意力量”合作伙伴关系 / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:771a55e451f3:occurrence:0003 | 16 | traumatic brain injury → 创伤性脑损伤 | 创伤性脑损伤 / 1 | 创伤性脑损伤 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0003 | 16 | Music as Medicine → “音乐即良药” | “音乐即良药” / 1 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0004 | 17 | Music as Medicine → “音乐即良药” | N/A / 0 | “音乐即良药” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:b3c4e6dc6446:occurrence:0002 | 17 | South Dakota Symphony Orchestra → 南达科他交响乐团 | 南达科他交响乐团 / 1 | 南达科他交响乐团 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:7938992040f8:occurrence:0001 | 17 | Creativity Connects → “创意联结” | “创意联结” / 1 | “创意联结” / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0013 | 17 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0005 | 17 | Music as Medicine → “音乐即良药” | N/A / 0 | “音乐即良药” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0006 | 17 | Music as Medicine → “音乐即良药” | N/A / 0 | “音乐即良药” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0007 | 17 | Music as Medicine → “音乐即良药” | N/A / 0 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0008 | 17 | Music as Medicine → “音乐即良药” | N/A / 0 | N/A / 0 | 1/1 | 0/0 | 0/0 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0009 | 18 | Music as Medicine → “音乐即良药” | N/A / 0 | “音乐即良药” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0010 | 18 | Music as Medicine → “音乐即良药” | N/A / 0 | “音乐即良药” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0011 | 18 | Music as Medicine → “音乐即良药” | N/A / 0 | “音乐即良药” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0012 | 18 | Music as Medicine → “音乐即良药” | “音乐即良药” / 1 | “音乐即良药” / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0013 | 18 | Music as Medicine → “音乐即良药” | N/A / 0 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:083f4c3d41e9:occurrence:0002 | 18 | NEA Office of Public Affairs → NEA公共事务办公室 | NEA公共事务办公室 / 1 | NEA公共事务办公室 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:b3c4e6dc6446:occurrence:0003 | 18 | South Dakota Symphony Orchestra → 南达科他交响乐团 | 南达科他交响乐团 / 1 | 南达科他交响乐团 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0014 | 18 | Music as Medicine → “音乐即良药” | N/A / 0 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:d60648442553:occurrence:0002 | 19 | Only Connect → “唯有联结” | “唯有联结” / 1 | 唯有联结 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0001 | 19 | Shakespeare Festival St. Louis → 圣路易斯莎士比亚戏剧节 | 圣路易斯莎士比亚戏剧节 / 1 | 圣路易斯莎士比亚戏剧节 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0001 | 19 | Shakespeare in the Streets → “街头莎士比亚”项目 | “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 / 1 | 1/1 | 1/1 | 0/1 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0014 | 19 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:28fc8d915725:occurrence:0002 | 19 | Bridging the Urban-Rural Divide through Theater → “以戏剧弥合城乡鸿沟” | “以戏剧弥合城乡鸿沟” / 1 | 以戏剧弥合城乡鸿沟 / 0 | 1/1 | 1/1 | 0/0 |
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0002 | 19 | Shakespeare in the Streets → “街头莎士比亚”项目 | “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0002 | 20 | Shakespeare Festival St. Louis → 圣路易斯莎士比亚戏剧节 | 圣路易斯莎士比亚戏剧节 / 1 | N/A / 0 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0003 | 20 | Shakespeare Festival St. Louis → 圣路易斯莎士比亚戏剧节 | 圣路易斯莎士比亚戏剧节 / 1 | 圣路易斯莎士比亚戏剧节 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0003 | 20 | Shakespeare in the Streets → “街头莎士比亚”项目 | “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0004 | 20 | Shakespeare Festival St. Louis → 圣路易斯莎士比亚戏剧节 | N/A / 0 | N/A / 0 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0005 | 20 | Shakespeare Festival St. Louis → 圣路易斯莎士比亚戏剧节 | 圣路易斯莎士比亚戏剧节 / 1 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:56e646c84930:occurrence:0004 | 20 | Shakespeare in the Streets → “街头莎士比亚”项目 | “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:21de906c67b6:occurrence:0001 | 20 | As You Like It → 《皆大欢喜》 | 《皆大欢喜》 / 1 | 《皆大欢喜》 / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:7938992040f8:occurrence:0002 | 21 | Creativity Connects → “创意联结” | “创意联结” / 1 | “创意联结” / 1 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0009 | 21 | Arts Endowment → 美国国家艺术基金会 | 美 国国家艺术基金会 / 0 | N/A / 0 | 1/1 | 1/0 | 1/0 |
| term:NEA_Arts-whole-en:21de906c67b6:occurrence:0002 | 22 | As You Like It → 《皆大欢喜》 | 《皆大欢喜》 / 1 | 《皆大欢喜》 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:21de906c67b6:occurrence:0003 | 23 | As You Like It → 《皆大欢喜》 | 《皆大欢喜》 / 1 | 《皆大欢喜》 / 1 | 1/1 | 1/0 | 0/0 |
| term:NEA_Arts-whole-en:f9375426b44d:occurrence:0010 | 23 | Arts Endowment → 美国国家艺术基金会 | 美国国家艺 术基金会 / 0 | 美国国家艺术基金会 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0015 | 24 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/1 | 1/1 |
| term:NEA_Arts-whole-en:704db9c19a61:occurrence:0016 | 24 | National Endowment for the Arts → 美国国家艺术基金会 | 美国国家艺术基金会 / 1 | 美国国家艺术基金会 / 1 | 1/1 | 1/0 | 1/0 |

Occurrence evidence: [paired](term_paired_occurrences.csv), [project](../project/term_audit/term_occurrences_detailed.csv), [baseline](../baseline/term_audit/term_occurrences_detailed.csv).

## Cross-page LTCR

| pair | pages | project spans / consistent | baseline spans / consistent | paired status / delta |
|---|---|---|---|---|
| 007048544f040751251944d92d6a0c679fa2b774901c720a13d785fed78bc1ab | 3↔4 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 02118acc30345c329a7c889fdf131e6795ba31d6402fbf66214b8b3c95c6b7dc | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个 问题” / 0 | True / 1 |
| 0241a709627ce48baf72f24eafa7dfd93870dfe6e75e53215bb6c8bc15eb24fa | 2↔16 | 美国国家艺术基金会 ↔ 艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| 026f83b0e3afac2bcadf99fe8e02edaab14dd3d2df9d7713fab8e57165596975 | 4↔5 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ 创意力量音乐治疗项目 / 0 | True / 1 |
| 027283ce99164e38faf5485041521ba26649c4832a887673296b82b73514fa73 | 17↔18 | N/A ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 0274dd77f04f7bbc5b4485ca0e69e444e3da14bf5a7482215d2b75a3e3c3625f | 2↔9 | 创意艺术疗法 ↔ 创意艺术疗法 / 1 | 创意艺术疗法 ↔ 创意艺术疗法 / 1 | True / 0 |
| 02fcb58e4e644528b20ff92de1b7ccce6ccaad7b0e5ba6d9dc8c086acab21bff | 4↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 0359db00dbff192784654dfd0005bd77ae3307a7b02617a256f969ec1eff04ef | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| 039b5bc01d264560686f8391b2e8b30e1b5175d5213e3dfcd26f97dd1948b3b0 | 17↔18 | N/A ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 040b99b2dfbef6e7070414de53e00f0d4f143c25ae98814178c0f94fbeef317c | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个 问题” / 0 | True / 1 |
| 042957cfe6f16fe97976998c5597cb87e5ad56b130e21f3eb054638029554aad | 2↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 05020f3d810e23c6dddc2ce6b72894da2cd529f0041146394fccccea0cef2fac | 12↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ 问出那个问题 / 1 | True / -1 |
| 0553d375ebf339cdaa3571fac2e30e1947e85b4c6d29742fdc302ff43b599b3d | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 0567bae4faba1e9a7ca0582f8138de975ba02c4d5be18dbfe1ff493f0a9fb9ed | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 05909c319ae169056617401bce576f6821e613827c7686d432145855aca45c55 | 19↔20 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | True / 0 |
| 05a463981797b3f287a62925eb7d2993bcee8eec6f73d620df44f6cab2147577 | 13↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 05f4414c838a47cde9ae00a83c77e673fafbd67a5dde093780511a6780dad475 | 12↔13 | “问出那个问题” ↔ 问出那个问题 / 0 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 0 |
| 060f2c4aa994b1cd31a6210d56c593df130e4386d77d49164c28f52e3ce18f67 | 4↔5 | “社区联结”项目 ↔ 社区连接 / 0 | “社区联结”项 目 ↔ 退伍军人社区联 结项目 / 0 | True / 0 |
| 0689b8f50bb9b4cb42dee8906f9855059e8765d02f179d062ccbc168451fc491 | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 06a018c3730a7ab1be0533453c6bcc398eed1f72840fba5bf49ee1e56c59605d | 9↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 06f1b6544b891525ba0a1f7ce03173fa18c7a79d166d38756fba7494d48c678f | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个 问题” ↔ “问出那个问题” / 0 | True / 1 |
| 0791aae954e5afefaea95e8923e1ef210cd88eb1ee527b9848c4d884b80a0554 | 5↔12 | 美 国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| 079d456e625b3249d27dfadd36498d0e7565b965ecafc78e837ade3f6b3a22d8 | 2↔4 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 0822951e7222e7171c86a560a1c0b391a6c3182c2aac3ce3dc0721ed86b31b1f | 6↔9 | 创意力量 ↔ 创意力量 / 1 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 1 |
| 0866b19cfcea1dcacfc57aad7e39e8a381b71e5e93866d8a9967a9632bde7d1e | 3↔9 | 创伤后应激障碍 ↔ 创伤后应激障碍 / 1 | 创伤后应激障碍 ↔ 创伤后应激障碍 / 1 | True / 0 |
| 099576a6b40d2a97e5dbc212f1d775e1bb57167105d0a2a76ea18649dc1a19b3 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| 09e3aec954cca1a5fd27e5fc14efe66436d039756ea149742f96ac0a7d01d1cd | 2↔12 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 0aac535f238eea3ea34e7d1f20d425e851f4c27b60ce710ed4347cb38e108beb | 13↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ 问出那个问题 / 1 | True / -1 |
| 0ba3bb1abe5595409aca3e9477cafb37a5d18ec69c34b6e6f5cec505c9272030 | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 0be8bd562381e7402a44189f37f8200b3ffde0841d861fae416d169baa13dc16 | 8↔13 | 美国国家艺术基金会 ↔ 美国国 家艺术基金会 / 0 | N/A ↔ 艺术基金会 /  | False / N/A |
| 0d498bc706fa0697117f58d54df4220e0dc60eba3fa5699d941c0ea21d678310 | 12↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 0d501670643dd8da02e142439ec556b5d6e56a3dc56de6d20d31a89946c96f97 | 2↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 0d87994fcc4af16a6fe2342e508f60041a28e1d290fab6a04f2b52a5905fde83 | 13↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 0f532dc8ce1df1449fcde4c29de437b7a3d1aa980e3c31e7565295fbdc6ac134 | 12↔17 | 美国国家艺术 基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 116d0ddc0b771635ae212ff3bc92857665f1f96902f5cb714be80850d32a2f15 | 13↔16 | 美国国 家艺术基金会 ↔ 艺术基金会 / 0 | 艺术基金会 ↔ N/A /  | False / N/A |
| 1282a265e0420123197b7af2abca7df11d69df30abba9d17e13f9ea6b28ffe7e | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 12ca4b32ebd97ac980595040689bf30823c117c1376159895ac52ef624e3feb0 | 5↔16 | 美 国国家艺术基金会 ↔ 美 国国家艺术基金会 / 1 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 13a6647fbce778f7dd8ccf4bdfbd9b69254b459f6c198fec92c56d46af74dba4 | 12↔24 | 美国国家艺术 基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 13cf674b356d1b36caaa833ca3b4e3f718dc5a5b6ac5094417aa37443c83a3d1 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 13ff2c67833dd2196030ed19ed4e8629bade9e987973a3343284369dec7df434 | 9↔16 | 创意力量 ↔ “创意力量”计划 / 0 | “创意力量”的面具制作项目 ↔ “创意力量”合作伙伴关系 / 0 | True / 0 |
| 1557a6e7d81b6e9fcfd2342156af7e2b17bdfc221762c3feb11a8de799ba4d87 | 16↔24 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| 155d7ffcf3f87fd2c76c4ee4fe81bcbae45589f8859777ba684964ea8bba76ff | 5↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | 创意力量音乐治疗项目 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| 164fa2369882c540b77b65350d54a3d15818de6faaef14b48f276548776a2f76 | 2↔8 | 美国国家艺术基金会 ↔ 艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| 168fa41b54e1d2536c918792aea2f9348feae44dc49bf13a041211fe316f372d | 2↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 16a5260218364df35a2f4dcb336994ba98add804ec1877f8d6440dacb5f82a4a | 8↔13 | 艺术基金会 ↔ 美国国 家艺术基金会 / 0 | N/A ↔ 艺术基金会 /  | False / N/A |
| 16ae1119bdb9012c5efa995ef3d692e28ad8902fbbe563ded32897880c1167b7 | 4↔5 | “社区联结”项目 ↔ 社区连接 / 0 | “社区联结”项目 ↔ 退伍军人社区联 结项目 / 0 | True / 0 |
| 1717f19e3cc6315a14066fbb3e312af2d27354f5f9546ec1f5b259b386369632 | 2↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| 1742abe2f950ddabe6074352af412749fc0af662f478023d6934521e69309098 | 3↔7 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 18bd65f29e34384d8eca5c3bac335785614309a24a3d46422f48804061ed5656 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 18bd93e31fc6160dbe757d3cc242aadd55f853fd8b7b83466b4260b864ae2f53 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个 问题” ↔ “问出那个问题” / 0 | True / 1 |
| 195044d3ee5bc8b00ee92938b716a7a75005f9bc1207a4c077c279f86d078421 | 3↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 196a8d94b6f3562a7ca045f5aa440c67a04223e37f8c3c44592fab7bb6f37141 | 2↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ 问出那个问题 / 1 | True / -1 |
| 19fe2a00a4f10c30cb3a71c4dcea10e7aa11a1031d7060b3748b6acffc388650 | 4↔5 | 回响之乐 ↔ 回响之乐 / 1 | 回响之乐 ↔ 回响之乐 / 1 | True / 0 |
| 1a1405cfad2248344d6a15d2352b095fdbfa6de47cdf590e37eb5ea7c096f9f8 | 2↔3 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| 1a3469dcc33046b8e748f88b38ecdf556a0282e80d5a6d92e08f599fcc631d3c | 8↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 1ac4222b1f53f469398fdf06c26e0096fcffded611dbdcc3302c882bd3b376ab | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| 1b5097d1c798034a62bf814c297f576d3079826549d098425208979813d4906c | 2↔17 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ “音乐即良药” / 0 | False / N/A |
| 1bc0cd43311341b86d99a1d1ec3d079bd2804bca1ea3b275ff4290c5866e9f0a | 4↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| 1c01b43a4be84b124145c8717243249a44f02d0db3195defef6d9ed2e9030e0d | 8↔9 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 1c55ff763b767544d3d9923edeca5323e38ce3c0f9f49efc6c99c8e7e9bdc67a | 4↔5 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项 目 ↔ “社区联结”项目 / 0 | True / 1 |
| 1c8483667b2e6d36b9e92260211eb479b143f4b6f8cfe57f8f31b9c4a08da88f | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| 1d0665a5efb11735575051da9835d905ecdc312ea51f99064532a1e9ef9c8a90 | 12↔16 | 美国国家艺术 基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 1daece676c6289258c512d138902c45a9739e6f06a011e09051173cc65e37bf9 | 3↔6 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| 1e1f0428fa8ba13a92f3ad25e959676eb1a88b40e2e7d5eb94dd09017786f96a | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | N/A ↔ N/A /  | False / N/A |
| 1e2e707f78f1fa8cedce43db17005b007e520270b9ba4ef0d10fe6adfdd494d4 | 2↔16 | “医疗环境中的音乐力量” ↔ “医疗环境中的音乐力量” / 1 | “医疗环境中的音乐力量” ↔ “医疗环境中的音乐力量” / 1 | True / 0 |
| 1e3db2db089273f2857523210174b6455ec93f382947319d7f021b28edb0c413 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个 问题” / 0 | True / 1 |
| 1ed0dde40472a245ff2236ba79210b2f8fce0124887f6bd916b224d46ca2e807 | 17↔18 | N/A ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| 1ef48670ddd855ec74b8a0ddd294837611945eb6bcab69b39187ed90f313a4c2 | 4↔13 | 该计划 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 1fb66d72fa1effca29f3c6ee27559bbab209e83625969837a557ac7863954619 | 8↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| 1fd306f337b2bb0405f1a42887a14c621af2f925320db85028c7ce6a589de396 | 12↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问 题” / 0 | True / 0 |
| 205a394e17f45371f49d8ec0b4f9f503672fb322301f5a36605747cd6e2690fa | 2↔16 | 音乐即良药 ↔ “音乐即良药” / 0 | 音乐即良药 ↔ N/A /  | False / N/A |
| 20a0894e54476a3c68740c2d796dee03f1ef189cda1c6184eebe5afa344114b1 | 16↔23 | 艺术基金会 ↔ 美国国家艺 术基金会 / 0 | N/A ↔ 美国国家艺术基金会 /  | False / N/A |
| 2313d99af8a2bd1f2e9a3e44022a052a52e3ec7a01169856c9cd16cd83fbd866 | 8↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| 23342a4a1cd0247efc338a4d87f55305c9e608492b7ce003ef266d35e1e572be | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 236413c84a03976e635f9542267c50e042f7fe19e8a02c278c435f36d0607a4b | 4↔5 | 该计划 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ 创意力量音乐治疗项目 / 0 | True / 0 |
| 248573f522c7e875b9aea5b11c67f08ccc211e4634c30b8c222ec68a00006460 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个问题” / 0 | True / 1 |
| 25bfe6fd46709da83b8ecd29a16d3b8fff8ffb8bd0842f6405e2a3fe66026a35 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| 25cebdf0e0e4c5666a07cb34db3e5d089bb403a2196e418cd365a481fb6a977d | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 268d40359d0c88183a02c28145cac37b896329bdac039a5896decea3060d81c0 | 8↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 26a0867a83e00bbbdc46c24bd80fae223237f525c8298a913d2ce022c429cfb2 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 26d82202b3e23f5b90df9f158f882d4f39b0339143bb716737669589286416c0 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 2719db9c81f00793d1ab3640c5f787f37f3dd56a1bd265333f9ebedb4be9b2e2 | 2↔9 | 创意力量 ↔ 创意力量 / 1 | 创意力量 ↔ “创意力量”的面具制作项目 / 0 | True / 1 |
| 276fa1d4b29f96ba1d104bb81db3ca386987cb22475bdd59cde964d65bbad6d7 | 2↔3 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 27746b3588308377d7cb6a98480b4f78f94d907cdb9274fbce286461fcf0e83a | 8↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| 27a1647e05842df11e0c7334a36c2351738a05b80cfc31e595781e5bf06cfaf6 | 3↔4 | “创意力量”计划 ↔ 该计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 28322377ce2d2f37fd90b440ac8de1920cf444b0c74d8603ae1d019d08cf0e2e | 3↔5 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| 283ca89c42604ca33a9c58ed8ff46ea6fa921a5bfceb1de98556eb392c2e47ca | 2↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 29273c040482e21a4bef19dbd15f6b62d5861b628700dd6da96792b7c829b222 | 4↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 2993472fb410db5461480d3e7bb78ddb1dfd7819df1991a6342e082ff0eb1a29 | 4↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| 2b4c99f87b2151e6bcb9b6c1ad3a0787f16555e6d4a002894da264455ec2a2de | 2↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 2b566007fc10690eb114d52bea579dd7cf2606f11d5dfeb090c230cef559aa05 | 2↔6 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| 2bb784522e27b12fb6979de5b41528585dc225d4801d041ffe364e0b3ebaaa37 | 8↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 2beb05cfc38434d9d76ca2f9385a9e26188932278a10712c34756a91acb988a0 | 2↔13 | 创意艺术疗法 ↔ 创意艺术疗法 / 1 | 创意艺术疗法 ↔ 创意艺术疗法 / 1 | True / 0 |
| 2c8ef02c07b0f873e2b59575d1aeaeb105c8ab7e846e749a3e9906d457ad78e8 | 2↔16 | 音乐即良药 ↔ 音乐 即良药 / 0 | 音乐即良药 ↔ “音乐即良药” / 0 | True / 0 |
| 2cbbf1ccf448d21c0e8aae746d45315dccf7e2d2c768c22869b72e9edf0dc63e | 8↔9 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 2ce60b45cfab3767c45e77c0c9e773f631bd87d871995558628e73dcfe0aad10 | 4↔5 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ 创意力量音乐治疗项目 / 0 | True / 1 |
| 2ce7c36b25a3cdefe7e9be1ff5b0c19c75e73b7697d828dd99ba06a5c54e15dd | 7↔9 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| 2d049c2a208d543c6785267c71acd1dc45c103753a7332cf13f00a13f141b101 | 2↔5 | 社区连接项目 ↔ 社区连接 / 0 | “社区联结”项目 ↔ 退伍军人社区联 结项目 / 0 | True / 0 |
| 2d3cd79b4150bb1bda1ea09fd798adbdbaa200fbb4b55ee9fd370e5833149c2d | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 2deccee1a5ce767126b7fe3716a65f44d081e1083732ce66f7f6697dca5ae859 | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| 2fa1deacd73448bfbbb4dfc97a5206a4e4cc1649ceaa31fccd028501b215f046 | 3↔5 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| 3016c38e9a7ade252f6af5e6d74102c5538797305bf6cbadb51c0db1362608de | 2↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 3082484624ca032a528b68d773df03dd843129d81f33f9e602d826eb1ba8de9d | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个问题” / 0 | True / 1 |
| 309d2e4629f6144ae700fb39c2390217426299dffff54df8e3465014bf672e4c | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| 30b9c0738d4d7519facde98ac965f89a82895cf67ae5dd18cb7868db0100d2ec | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 3162fe587af1fae0842b61e22ffa120f8c216e0dfd25dd8fdcc7fadd732ed0e2 | 8↔21 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| 32a6a587444947a3850076496f5bd9b46de6e29f048ec9cfefbea8301f206a6d | 22↔23 | 《皆大欢喜》 ↔ 《皆大欢喜》 / 1 | 《皆大欢喜》 ↔ 《皆大欢喜》 / 1 | True / 0 |
| 32c5ad15c279c83b7cf0a23ff6d498bd9016ec4c26c900216051548af04a62a0 | 13↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 32c762fa3bf51c9f4c940af2563b70d8b90e63c64017a9914e148aa6e8b018f9 | 12↔13 | 克拉克默斯县艺术联盟 ↔ 克拉克默斯县艺术联盟 / 1 | 克拉克默斯县艺术联盟 ↔ 克拉克默斯县艺术联盟 / 1 | True / 0 |
| 32ed01dc01703abad97edf512f088966324c18c14a625af4a87b3c993921d92c | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 33343fd9ca169dff74891d77fac711b99a20cd2e4bddf3b8e0c07c457a122053 | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 33e977dd4a5cbef5ff3e5e1647e9976c332e11bf0f11c74f66a4fde53b4b50d0 | 4↔5 | 回响之乐 ↔ N/A /  | 回响之乐 ↔ N/A /  | False / N/A |
| 342ea1bff7ea9066be08360572f3bdf5fc95263a682bfcb3fcef5e4df70efcc1 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 353a5bf01c7a3e7e1c1bf09781999d7abda2ede34ef76f6f64996cecce2f1e3b | 12↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 355d33c0e88eaf4fb1d75356e7e429ecd5b383a3c902bdc7797f55008cd7ddfc | 5↔6 | 社区连接 ↔ “社区联结”项目 / 0 | 退伍军人社区联 结项目 ↔ “社区联结”项目 / 0 | True / 0 |
| 35f4e8e166a9cc4851d590879cf5a5de0a9be17fb19f65520aad3fa9ff1d5c0b | 2↔9 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| 37583f6a7a5a6db184b771cb2fe58ac86fa0aad2ab9fd07523e8c093b3a04983 | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 39f22ef2a06ab2aa67a65f5a73b501583380228b440fd5866c08a4158afdba22 | 12↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个 问题” / 0 | True / 0 |
| 3a486043a9bac3274457f2f1bc1cce366c3f04f76a1e5db1903ba038ad980175 | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 3a90cdd483a0e346ec422756de0e6acf61b271fb9e14dc1652b1df29df28226c | 2↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 3aa6940f30be405c157b75a5d7ae64c60f0dadfc2a87302a454d07954f320a77 | 8↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| 3aeabe5e3bd227face71e82e4d0dac477b94c35acdb3c611e191cfaa2e288f55 | 2↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 3b584906f2a15719411ed0dbd40611757f46eb30860e85861862f9ec0a1950dc | 6↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 3bc422ba2654d16a713752e1506b1665adeba71503cc1cd9692b3696ea581437 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 3bf313284d657bb4b9011734b6d8110fed977d4b8f66bc51af682ef0429d9151 | 16↔18 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 3c49afd95507d83a27093089143ddc94cde22b926fe7a69a340f748a486aeb80 | 4↔6 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 3dd319bc5d30b27c767c64ea4aa0b6c314bf807e06b1cf8f3870f34ab295501d | 17↔18 | N/A ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| 3dd4ca9099d3e94514742aca24957d52b39a7a2ccefd22e3f1d45dea3ec3cea7 | 4↔7 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 3dd8d9866cc0047ebb61fcc3f9efef4115cf43ed2815bd8ebb72da86079ec9ec | 5↔8 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 3e469c6a3095021caa9c245b7a75e526e11dee72df1e28e7c94c505304ac1549 | 4↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 3ec5c738e990ed9eed590ba3a776183dee9f1c7f9203a0db3649538b479eb795 | 8↔9 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 3f199cd193d3112e7b5392922f58330ca846d2028ffeb857578d08f913fbd4d5 | 21↔23 | 美 国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | N/A ↔ 美国国家艺术基金会 /  | False / N/A |
| 3f6d0ea98e27db594d89df8eb7f274797f84a5ddd9f1c4665bb54981cad1bf3a | 19↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 4038dc51bd5c763bf04b21910932c368647cbc88c83c29dde8a444567e757407 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 41206b718aecc18dd0ec7166cf1b9929e6a4750b7c648218f7704297cdbae892 | 5↔8 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 41a261781eaca736c076d4de2f4c8189df713a9cbdba65b8ea7546c2c3b0c6b7 | 1↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 42032054572614a91361ee6f552b180da34320f7b68ace99301a161a205cb8dd | 2↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 42524422a96c7ed6a5dccae2860e52b10d86596ee35b8c420427a49396a98185 | 20↔22 | 《皆大欢喜》 ↔ 《皆大欢喜》 / 1 | 《皆大欢喜》 ↔ 《皆大欢喜》 / 1 | True / 0 |
| 42cd30840098d5cdf6df2739baeb6a7ac017c6e87e11af7e2b0abf794de322fe | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个问题” / 0 | True / 1 |
| 43afa1c91ddc22fb9585a8b90b5a15041a7fa534ca3f6790ad3bfc929ab0e3ae | 19↔20 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | True / 0 |
| 43c8b44658fd7935b150cd22c448ef352969f9a9ea47dc1f020afcffffb53392 | 9↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| 43c9a825cad35f741a6c7da37edaefe6d05f080824ad5aa023d57d52afc64d94 | 2↔16 | 美国国家艺术基金会 ↔ 艺术基金会 / 0 | 艺术基金会 ↔ N/A /  | False / N/A |
| 44d89ca6829f28566f6a4271e4a4d3e04b8c1752f385da79d5e28476f5e0890c | 2↔13 | 问出那个问题 ↔ 问出那个问题 / 1 | 问出那个问题 ↔ 问出那个问题 / 1 | True / 0 |
| 44ef4a00bafc9bf2e8d1be2ac58a62fd2d6394f0c3eda17586f1f87bc7a680e9 | 4↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 46c967b5e9be8662917ee959053b31651efd905e4d093d3dca26c30141ae4260 | 2↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 46ee264d7de4aa837c4624be3b249415e61d30efc2beb087113bc62ec3b28c0e | 8↔23 | 艺术基金 ↔ 美国国家艺 术基金会 / 0 | N/A ↔ 美国国家艺术基金会 /  | False / N/A |
| 46f012556c6dbebd10787de0e5ebd0a537463a4221b2c31f451b859e0955910c | 2↔8 | 美国国家艺术基金会 ↔ 艺术基金会 / 0 | 艺术基金会 ↔ N/A /  | False / N/A |
| 47049844f07f2e23245a82962b53f83b0124b436bc631cefffebeeaa7e4dc2aa | 12↔24 | 美国国家艺术 基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 476e391d54f3aa2be140e62561201baee9cceddb69cbc1a8087af6e6285faad5 | 2↔13 | 美国国家艺术基金会 ↔ 美国国 家艺术基金会 / 0 | 艺术基金会 ↔ 艺术基金会 / 1 | True / -1 |
| 47cf974abe072f725fede32eb8aeb16743f0300288e71c8488cb9bc35fd5f67f | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 47eb808718e682376c1a4d5b73f979d7fd29e96100755fcf22c66f228464d9a1 | 4↔5 | 回响之乐 ↔ N/A /  | 回响之乐 ↔ N/A /  | False / N/A |
| 4869d9c14da06a233163ce0d95973d75f039c38296c9672db5117bf25ff3c0d3 | 5↔24 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 48e17a40bc9b31685d796a5f98b1aeac624359294869b3867cd5de079677a908 | 13↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 490262f5209ae043d8ad851148cd3a268f3b791c083c621da0e718be33c201ff | 20↔23 | 《皆大欢喜》 ↔ 《皆大欢喜》 / 1 | 《皆大欢喜》 ↔ 《皆大欢喜》 / 1 | True / 0 |
| 4aefc744d38b781ec556d760443d23b059e6d4983fca667e45519ad75164a308 | 4↔16 | 该计划 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 0 |
| 4e34446b1b052179a5364d1c8fc65a4ed11350b0d3f642b176b5b9ea43bbe7c1 | 2↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金 会 / 1 | True / -1 |
| 4f71334287d8e00ac2a6f8ffbbacc9ec64ea40957112b123833e6805ffc8066f | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| 4f98853771838caf26764148321114865715c3d4fbf0413b40c1a9d72f6b6101 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| 501610f63930fea0bb1b4bdf90f2492a7adb71755547e9f8552107edfd7271f9 | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个 问题” / 0 | True / 1 |
| 51546081662ea6e5d578104f386393d875339fc9806d69cf21f8c48ac5026d69 | 17↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 516fd4dc0538e737d5c90d6c45f12baeab5c6f5c6c59858f6e2e29b5fa5a2901 | 2↔19 | 唯有联结 ↔ “唯有联结” / 0 | 唯有联结 ↔ 唯有联结 / 1 | True / -1 |
| 51a24bc534fc65fb5bdf5a6581e9839de18be6d4bd4cb24b2350b4b44dad9d44 | 3↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 52605fa27c0ffa437b51e478d0238c1a54756dab756f8368cdb23f4096467067 | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 52a241f6d72449868c5c822c583b25eeb70644dfd8f42c0522b6954e189ea5f3 | 17↔18 | N/A ↔ “音乐即良药” /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 52dbccb43bb6d549b616aaa29e11753ecb53770de6c1f9e1666df54586708b93 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 53492bc74dbe7ecc4f7a13b229f571e202322a5a202f29b4835e36c463669717 | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 53c88b641aa9a9625ec5d28646938f5401c2d3c7a953d3c996acb51f7d49e720 | 19↔20 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | True / 0 |
| 53e8411196e3dfdb6667b9e783044eadda7aee91d18be4374f94b379efb68d6f | 6↔16 | 创伤性脑损伤 ↔ 创伤性脑损伤 / 1 | 创伤性脑损伤 ↔ 创伤性脑损伤 / 1 | True / 0 |
| 54dc16b59c58952d213d34a67c3b32c41e62863529a1ba163cde22a4e600d5bb | 2↔18 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ “音乐即良药” / 0 | False / N/A |
| 55005075537b77538c20f3884ac39f21bbfc0f063361c0bcef481bd47fa3d398 | 3↔6 | 创伤性脑损伤 ↔ 创伤性脑损伤 / 1 | 创伤性脑损伤 ↔ 创伤性脑损伤 / 1 | True / 0 |
| 552522ec0bbef83327a5a80084d371a015abd4a3622973c7e664b857c7461a80 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 5564bc7d7d246ba3b1777019a3721064ffcdcff21000cc4f152162bc6cdc838b | 13↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 55a1c517bee8fe3031435bac9703f8827f43162aa8e4ba87497298f963342b6a | 2↔7 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| 55b67a84ab6d6db81305427c479ab6cb1e22fa6d2f4aa663b4a110b3c13eebe2 | 8↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 55cfdd23d7780ab6f495e81181ba6f22f1de115bb6a2abdfcfa3c92d55e7d604 | 4↔7 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 564b67749f2c8128eeca086f95e01979d58bb3f7d84516895a10daaf1003d3c6 | 4↔5 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ 创意力量音乐治疗项目 / 0 | True / 1 |
| 566604de8c2e3db36641b291caf8e22ad773dbeb9185f1caf3228222a7207745 | 5↔6 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / 0 |
| 5707737643986030dd5cbb9fd267d7cd16adc16a572ee67b0b402292351dce22 | 2↔17 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ N/A /  | False / N/A |
| 58490736e956f37521e9bd699994e5a2cc5bd44290ed1db1586b1b0ad36af8a7 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个 问题” ↔ “问出那个问题” / 0 | True / 1 |
| 58679e6031fca88a59203c67e0043c08264bfcf9647b9757eed6b639e3cca277 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个 问题” / 0 | True / 1 |
| 58b3ee86978cc1cf4a22b4413b164a0f7c547b37ba0a2880567362cc5326f3c9 | 4↔6 | 该计划 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 594595af4fed5ad4f5cd78a9b2a17bbde926be5a4927f5e32fcc78f43c5ee251 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 5997c328ce581189e3591616b2a5faca863ec49af928a6fe6c992ff82da10a71 | 3↔6 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 5ab9efa608ac3b04d33e6454b4305bcb1382d05b5add68c436648bbdce0ace3e | 2↔6 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 5b8ce4bbb289dae529d6c093830ad72f933059e642233f39ebfc3670dab1bcf2 | 4↔24 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 5c4b1107a4c1a315d729fa6b7a8fae5f48054894130d38b3862078223b12b0ac | 5↔8 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 5d08a5cce04dd5af2b67c45d7905a247eba77dc58752100886784bb78c81999d | 12↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 5d31c7d63513dbb4ae3b3f8e0a5e0e85d8bcd0f33bce7b9f1063e68e1321aaf0 | 1↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 5d37babb37a7260636b0e2281722f474866d25fb19b8318a891f2ed4c596a91e | 2↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 5f364c758f0cac7f37932ca5575df48cdca7a7061713c49bbb6775a24b140442 | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 5f51738112a9f0bd15f33ee35a1e64746ac92dc170cf0992a86cfe662379f101 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 5fa0603bc78ac885c9055154d580fa19b1e8ec81bcb25dfcd71f330b0d23b9fe | 16↔18 | “音乐即良药” ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| 5fa621c3b80e7551d41c07bd7768a8eaf330b6c2d5c2d6e2794b7f008f672e07 | 4↔6 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 605787eb6ca79124c977c1698ad00d4486f69e257c7ef75355a4d5fb33833281 | 12↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 617ee3092f979301405d1d9b242a1411bb1b322c812dbff1030ef20aa9d7e747 | 6↔16 | 创意力量 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 0 |
| 61ca2f6f0f62b76a24503fe79fd966c515208ef073b19526083ef983f06fc30f | 9↔13 | 创意艺术疗法 ↔ 创意艺术疗法 / 1 | 创意艺术疗法 ↔ 创意艺术疗法 / 1 | True / 0 |
| 6224012916d1987f97e21c8d2d2dc605d11f5bc8fc27081662b35d84c48d2d1f | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 62f1e920a9f8b326411cfbbd33e3dafc4e18e89d64df1f8120de8139843edd0c | 16↔17 | 南达科他交响乐团 ↔ 南达科他交响乐团 / 1 | 南达科他交响乐团 ↔ 南达科他交响乐团 / 1 | True / 0 |
| 63297a79ceb0f3d0d4f82f31d816ba78460dabd22d98b70330a3ec6dad14b678 | 2↔9 | 创意力量 ↔ 创意力量计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| 63e6b771155f760d7758d8051b7c4d81035f259c4f20def644e11d6f8aba8d5d | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 63f11effc3f7ab06e3ab842fca42cb2829a9b22c0c6c7adee447cd85b2be7cff | 16↔17 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| 645de0d53f98de068fac48009b7c84f493f0c72970be661183f30104ed0bb2ef | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 646c856455c7f84a205a03d4f7e8d64de4180965e850e09f6125ca6bd822a26e | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| 64a0acf2009dfcdfc57301e6fc77af9bbf3bc175568933fa9a349e79f84f5f0a | 2↔16 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”合作伙伴关系 / 0 | True / 0 |
| 64d11c3d77defcfcd3f721b84b472ed5053e0682b724715ca4a132ba4a46f613 | 4↔8 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 64dac40b53215e6bbcc815846d3d01dd1b99f7427e0ee1c3a8d673c28269dd37 | 4↔6 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 64f6cba6a4ace6c9f06b0e62673caf002097c0e62ab7341f72996da1d756ea5c | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| 64ffb740dfb553c8f19fc54f6eb4cd8b71243ee033ec9d6db5c49cc978a9e30b | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个问题” / 0 | True / 1 |
| 6585def3078a378fb50afac8dad6f56075f81a211c0e225e5787247cf61914b2 | 4↔5 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项 目 ↔ “社区联结”项目 / 0 | True / 1 |
| 65b7b6d294aec0b1df32abe773278d6550ef3a1bfb705753f04ab65adf2f4711 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 66051f561189cb07d7aa4bef466df30453a5137229fb05a202ecd46c4960f8ad | 17↔18 | 南达科他交响乐团 ↔ 南达科他交响乐团 / 1 | 南达科他交响乐团 ↔ 南达科他交响乐团 / 1 | True / 0 |
| 661ce0a6dc426d3857a7f8758f33a99f898acd90c855043507127faf4f228610 | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| 668468f4ea508337fd6c29dab682562bfb5c089da69836983e52f9a66cc18696 | 5↔24 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 66a67d6a76acb9feb7255d156023f4e336aed19c7c973554d35e91e850940ea0 | 5↔6 | “创意力量”计划 ↔ “创意力量”计划 / 1 | 创意力量音乐治疗项目 ↔ “创意力量”计划 / 0 | True / 1 |
| 66dccb464c339add69b9aeea708a53b3982aaa6d51ece2c20f2c57d19877d7c0 | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 66f250421f27a6c68b0f1e1577c22f6ec3a3441e9bf605541e7ea1a8bf84add4 | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 684da142aba20e6106083bb16c6bc57ba36990a81f19101d71259ee2e056c494 | 17↔18 | N/A ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 6916e5c7438b80227edfbb3536d78c98d80c1f2552585c0cb419420b95fe01e8 | 2↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金 会 / 1 | True / -1 |
| 69b2b99c0d2a7e2a80ab49605d2d9b28c8ba33ea0a039cf1282402671ea9da75 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问 题” / 1 | True / 0 |
| 6a5321051334fffef863036ac3a40458422488e5e723027a1cc3822733dd52e8 | 17↔18 | N/A ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 6a9efa5285462ef42d66d7e9ec53b77c434b28d123afd3ec661900b278b2098a | 1↔2 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 1 |
| 6b17544bb315075ee4ee7159b660a9293c1d14a4d302fefaed497b7786d86d08 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个问题” / 0 | True / 1 |
| 6b861e5c56141aed94933ed83325a8d1782181b443523c65e9b5d6bf9feef7e2 | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 6caf70a075d3490e6da7b37f766f5e25f0a8e415aa0c61a7397c2fbfc95f9c05 | 8↔10 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | N/A ↔ N/A /  | False / N/A |
| 6de7a32f8bc4ad471045f2f353ab468dfb15e0fbe922da3ed55f253053fd4584 | 16↔18 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| 6e3b593ec8e6e3f589df21c5e86e5c4fa11be67a2babc254e88fbea08972be85 | 12↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 6e50039b8c09a9ecd5022f5ca2497fbfd19e21cbb463dd53e8ceedfaff5b43f5 | 16↔18 | “音乐即良药” ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 6e68bbd9b94aed6925601bcb74abac72446743f9862c4e8f95077a77977edcf0 | 17↔18 | N/A ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 6e954695f0352323a4713e707b46c612b901476d68985dcb1d9bbfdf88c9761b | 2↔4 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 703feeac7db995b989d392a646afed1d4b9de4d6750633f57c229515d019e695 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ 问出那个问题 / 0 | True / 1 |
| 70fd01ded44616b83b59b2b2b5aed4731060e3b198114e7cf8c2cbf787895754 | 5↔9 | “创意力量”计划 ↔ 创意力量 / 0 | 创意力量音乐治疗项目 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| 710ff9deb99b774ec9d6f60ba9345e1a89e79684f70b056af95f80d9a49c9366 | 2↔4 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺 术基金会 / 0 | True / 0 |
| 722e37e7ad5877811398f24446c7dac5c51a8a08e3d16fea2dccd3b98a5e256d | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 741302d8873192ca21b8281b862f0d69bc5f5a095000aaf8a6beb27c38772991 | 2↔13 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| 74d8050bc7c3d9a0e137e82eb211fd4887051f9da47290ff928e035c0a40dc8c | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| 75784c820e6e0069a3adfcc9df84cfee6224a294d5090cda858eafb2631c6aa3 | 2↔8 | 美国国家艺术基金会 ↔ 艺术基金 / 0 | 艺术基金会 ↔ N/A /  | False / N/A |
| 7593f6802d4f37042cc21131a1abb20c7b8c13fcb515015b360460bef6b9e5af | 16↔21 | 艺术基金会 ↔ 美 国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| 75d754f5706b23fdb3945b0501a0b257b1007a2370b41f3fa9a9f5e853b94d8b | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 7629b30712eb9f16494c3eddd1f952291370ae8c647559c7bb2742ee1700cf30 | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 76b5694251c141441511a3dae3a3c2e2c20f737599f2a017131b9d085eac4400 | 11↔18 | NEA公共事务 办公室 ↔ NEA公共事务办公室 / 0 | NEA公共事务办公 室 ↔ NEA公共事务办公室 / 0 | True / 0 |
| 76cc35748f47dfa96ad927a165a3cc0d8f904129852191df1d577d6561d8c238 | 1↔2 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 1 |
| 76ef300024d06d26ab2a1699dfc820059086a8349306dcc2dc436d31829704ef | 2↔5 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| 77b59bca3ccbb516b342c91f2a2a9b6fa589fad2d2c9a6a9cebe78c2aa7f3232 | 2↔13 | 美国国家艺术基金会 ↔ 美国国 家艺术基金会 / 0 | N/A ↔ 艺术基金会 /  | False / N/A |
| 78a7b8b44b30fbcacd1780b8ee26310e3be17cf972a0f6ab11ad69a40afe11a7 | 8↔16 | 美国国家艺术基金会 ↔ 艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| 78d1fe32d5cd479666f2447b58d9419b54b70ae4fc7fa36f875bfebe80ccbd0b | 2↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 7a3f4c5930a0966da125b3c42153c7a63e2b9d8483795a0267dc8310b4a5ff25 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| 7afb9c1782dbe453d67a5b0699eaa4807a7b7a259c711ce3fef7fdbd72873955 | 2↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问 题” / 0 | True / 0 |
| 7b6bda42f923d33ee747975fdf57d52a84b85bb4876e457bc1a9e8f4919e9d82 | 2↔18 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ N/A /  | False / N/A |
| 7bcd48583f52f4dbc5da3b539c25d1a38c7cc41534650928fdadf6838fbc070a | 5↔7 | “创意力量”计划 ↔ “创意力量”计划 / 1 | 创意力量音乐治疗项目 ↔ “创意力量”计划 / 0 | True / 1 |
| 7bdb97cc96d319a5a9de60a04edccc4620e9685b1835d4b7faee71cc80bc22d2 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 7c364ca2a171dca9a6a4c699890eb3fa91e66b27f574c9190956946d653bbd1d | 17↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 7c7dbf72e651c12e8409852e5eb96fdb3ee993dd2d4d40d20de7d544a8f1e5de | 2↔12 | N/A ↔ 一个公共卫生与艺术倡议，旨在帮 助预防自杀 /  | 一项助力预防自杀的公共卫生与艺术倡议 ↔ 一项公共卫生与艺术倡议，旨在帮 助预防自杀 / 0 | False / N/A |
| 7ccd18e132681ddc327e2e83432a857389ef32bca1214df35bc2b3b520835ddf | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 7d207b2428820b021701685b176a733b4ade4f46451d514be6d6587ba00feadc | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 7e1d340a60f768a3bad794757baebc956716879ff5c69e8322e6ff0e8fcfc8a8 | 17↔18 | N/A ↔ “音乐即良药” /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 7e8443289c337fd1459b816fcf111a6cf77cc265a31edad29c13512fff102096 | 4↔7 | 该计划 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 7ef64a458b5a0599635966e289b1cbf430eedda578cf98bd7ffc9d2232936b43 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 7f1deeca79b9a0c9edcd3bb629112228391da69e4df1e2c7869df70414db79ed | 4↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| 7f9c65a86cbd63b36150a3e97036a4a39a02c70e9cf4fcc0b8ed6629f19896d9 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| 802bdd79b2438ad332044aaee0112ade9a36c61b0e048421da1d40ea892f5e0a | 17↔18 | N/A ↔ “音乐即良药” /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 80f4f2d4b00268effcd97d67b2bda4f9c93bbf569373ba1613aff2541fdd128d | 2↔10 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | N/A ↔ N/A /  | False / N/A |
| 81270f96e251d3a4b0e6e3206078f8e976e9b3292cfa87e458a3f88cc7d3defd | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 8137855839a5c408e7ea76359d8a16b2960188c20a361e410a936704f48fd606 | 2↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 81d7419aecd7e9d8a6a4e605e7e84c0687bef742c919da9621fb1963c6785b01 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 82535598d2c64c9c7b1c08ea12cb6aad42b50e2ce14d9eab1a9f03fffcfc61e1 | 16↔17 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| 827dbc04a42ad4381c86ce620d94c95d7d8906b10f08c3bcc8270885ff1dd1f6 | 4↔8 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 831c3ffdaf533ec7096ed71c884cd78603562541d5c2806e3f885f855eda0cc5 | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| 8372f36f3c1ad56ccd660319bb9a1f61ebfeef87a1348276f3ca10c8adc85a6c | 4↔9 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 83eef6bae7214c548b89867c6593ea0aac2e87e50e47b834c3bb854876368828 | 8↔16 | 艺术基金 ↔ 艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| 83f03a77133af19c522b38d7762ebc01d522f546e8233097427163d8a707c125 | 8↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 841bc90fb19bec8888ea85c5a5ee07efe6de1db53ea005c2c240fd881262022e | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 84b9b5d66487278ab429ce44ce68afbad45faa47308354b92b2b29250f1c0aad | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| 84d19a2542acf61a733b5302ee97ed8f91a6a750f033e1e9b65c38489134dd0e | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 877a9f152b10cced8d696ad69325dc85bd3d92b04ff1007606b89fd0f74a4144 | 16↔18 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 8804c05d1dff240854869dbecbc9f8c34224d76110f652266bc739ce3ce15e80 | 8↔10 | 艺术基金 ↔ 美国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| 888a4e846e7466fe532292ebcc3cbd777f74bfc873346b9cf381f9ea25814d7f | 2↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| 89767e1e63efc347ab178877b366666e3c2a94e47a316df243d59d63476d2638 | 16↔18 | “音乐即良药” ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 899609c081b71e246365c4001b784dd0a4f78d243c745299b749d4bcbf35d8a9 | 1↔9 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 8bb53c00f62671162cdb63aaa62f2e54a345bc6132936df517fc6f79304cc658 | 4↔6 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / 0 |
| 8c5d6f88e6bd8f16d9a9245f92c059590f53a5f41ebc21a87a96c84002d0c725 | 2↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 8cbd48e5a34e7d97641a79cadb7777efbff979469102614ff05fac695eb58b78 | 2↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问 题” / 0 | True / 0 |
| 8d00f958522f95894edf20830e6ccbb2c863a2e62a25b98235da6eacf9b087d0 | 1↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 8d8dee4ecc9dcfe28ca6de34684014beb9a44070e516c5531a4b9d04908a9422 | 17↔18 | N/A ↔ “音乐即良药” /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 8e127ef81fa4ed447334070f1e880d5831f11d8f235baea375740c4ee392f6d0 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 8e2092d38a544852031fc94c9ccf22f4307d3ce900b25c9b0bd597bd124a7e32 | 2↔7 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 8ea5543dd85b1eb5d95ef8e9b1d219f6671098fa91091b9228c8ac1bfae267b0 | 2↔4 | 创意力量 ↔ 该计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| 8f18cc600da1fc9e30333e8f2d12ff5faa14c5c228f07fb1f40641f8c11643af | 2↔17 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ “音乐即良药” / 0 | False / N/A |
| 906cb45298b3284afa69ca03abf277d370e008dbc8aef79f9e1f0515d47b23fd | 4↔7 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| 90a107b7ae08d9829cf32aec05f55039249ae8257f1dd32dde4f8873b7da4a9c | 4↔9 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| 90d4786f22a264f9cf4ee3c4a7dce0b09a60b273e9be9bd4f4cbd40caf361132 | 17↔18 | N/A ↔ “音乐即良药” /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 90f3001a465969c71c17e83677a1c536f005c314d17f3ceb4cd8bf84e1dd1ecf | 19↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 915e0c861a1b955be8e4386d4b8dadc51c5726b4607e6fd2213f6282d0014c17 | 8↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 91e9be406e94a3913111f1a361efb7d060da09a6154a6b53385bc5412c434350 | 5↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | 创意力量音乐治疗项目 ↔ “创意力量”计划 / 0 | True / 0 |
| 921f4b733c82d97e6486ea0830cdeae64f098a059d0692cda5c2d81fd1f42552 | 16↔18 | “音乐即良药” ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| 924243e423013770b581d475ab0cd6d462c8921830ecd1c1644f5b77fc7c0cce | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个 问题” / 0 | True / 1 |
| 9351846a5dc327f5f24c215a4af4e30d5ca9d96b2607038eb54a515c4706e88c | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 9354eac4e991d0c73aaab87969d6c243c058f1eb5ffae6ee00161b3fe4cc3027 | 4↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 9362d744d6ef226e0f941b44631c1e088bdc8ba196df500aa4d93d4de55cb537 | 16↔18 | 音乐 即良药 ↔ “音乐即良药” / 0 | “音乐即良药” ↔ “音乐即良药” / 1 | True / -1 |
| 936a22d1fe87ef7f24fd7ae80a3b1d54fac78657f531aceb9d1d1a39be2109bd | 4↔9 | 该计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 93e8e423571ffbe2dffb3b564e5841008e9bc6a28b6ec002d2c6c04317696e4c | 16↔17 | “音乐即良药” ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| 941fb5eb65bd9b893e89aff8f8060e567fc5a2e59c394b6158d18e3d64919280 | 2↔23 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | 艺术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 9450c3a482c9b5ad48529bf5cc53e9c30e1e3714a616efe879becc0de6038fc9 | 16↔18 | 南达科他交响乐团 ↔ 南达科他交响乐团 / 1 | 南达科他交响乐团 ↔ 南达科他交响乐团 / 1 | True / 0 |
| 9458df35345741abad1cd53d0cb5fcc6abe6efd981404832f990847fb80a65dc | 2↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 966f2594911af2a658f09ada2997681afa8b19a1c9a1b7c543411d241c187f65 | 3↔4 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项 目 / 0 | True / 0 |
| 96a634fd8b198108c13ea749cb232f06cbb567d332ac5b52d97efd6caaa9e374 | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个 问题” / 0 | True / 1 |
| 96beaca9457d7b8cef89bbcbe0d5424eee1da37bd8f058022176f9fa7bd35371 | 2↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| 96d4e587a3632a676e974342c2891c648824742fb80bda3d0804544e7aa6c8ad | 2↔5 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺 术基金会 / 0 | True / 0 |
| 97493845e3d25014719e6c4d225693d793c6ca2f56350c602fdc6bfbf7c728c7 | 2↔12 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| 97535f338b46fda0b6de7d2346483356c66ff8f32ed33526f81ba122a8543b4b | 3↔4 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| 97b732b056e6c017f5d6a153f3e512a7b8c496b1eeea50b5306ef04c8af1f59f | 3↔16 | 创伤性脑损伤 ↔ 创伤性脑损伤 / 1 | 创伤性脑损伤 ↔ 创伤性脑损伤 / 1 | True / 0 |
| 984c6599abf2fff57f384b7dff6c43344203edfbfa7647c9431fcb407d7f067f | 2↔4 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项 目 / 0 | True / 0 |
| 99280ace85ca898e665efa9c26b1e387caea95058d8722192bb205ca4d2812a7 | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| 9939fc728685c0ebf336b2b91f275af6aa0e603b42a83f718579a9e474aeb352 | 17↔18 | N/A ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| 993c737d3ad4eb3b675075e3e2fc0c8a8776f666771659da8aa55483318842a3 | 9↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| 998f7e8257cec9a73485642e412010e27707ebb766708491bee5cd30cb62e69a | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| 9a0df7072207de15a20d32617be5a78817af4e4f9ba1fb1d9731f6623ac7c146 | 2↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个 问题” / 0 | True / 0 |
| 9a355fb3bbe61ce59638150684502a0f350a0e9e689895e2c651f7de0b4eaf40 | 2↔17 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ N/A /  | False / N/A |
| 9c0d9a0b5e84d7406a96264ff59e964466716ec41e355ef39b2bc42e99b78f0d | 2↔4 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| 9c68fe2bbc851f730f95126249e643b5a1be3b00865382bc2fdb6a57d89f1217 | 4↔6 | 该计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 9cf055385a0f732ea82c7814865da333921bfd538c21ee87d0eab2961801073b | 2↔5 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ 创意力量音乐治疗项目 / 0 | True / 1 |
| 9e6a5d1510007619ad4f869e6e9d32d1bc109d0496fad0f88f2aa242a0c75272 | 2↔6 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| 9fcd15f9803d693fdbe82dda112387780b774939956a915ead0999bc46e9125f | 10↔16 | 美国国家艺术基金会 ↔ 艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| a08c4c92459e1bfebba91454df67e3dcaf2f811baf4a9efbdd84a10c8bbc4ecf | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| a146f362420dacb69e1ac74f320728c6743cb64883f3f664051e3b44bd07378a | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| a19abe73e4c4513412df033548e41e5359af7a92fdded0f46ecb8818dd343380 | 16↔17 | “音乐即良药” ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| a1eb3c69e1c3dd49b8e2b5e7aa39559c30be239b2841dfe22007e03256bc33dc | 2↔18 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ “音乐即良药” / 0 | False / N/A |
| a22e8a3c2e4454b8cb775791fdf17e13dc5f72ede882b9b9a721fe794185362a | 16↔17 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| a289e46e33897dae6e57e18a52a98a2b7d8292e0b75c212b773f989abbf8e1ff | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| a47bc0ddbbb87ffaf6da014b37709dd48c5c50cdb3f589226e8481e22b553fd5 | 8↔21 | 艺术基金会 ↔ 美 国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| a498860c1d6736ba14be891107b6f3841134a6903cb26adadd4506cdfdf18b6c | 10↔13 | 美国国家艺术基金会 ↔ 美国国 家艺术基金会 / 0 | N/A ↔ 艺术基金会 /  | False / N/A |
| a535dd10a57b731f901d40c3fe0b4289fc5224ef0a4c7c71fa592cf8a2769e67 | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| a5c21c249e9f50cdd533442e82b4d3373838c3169097c7e4e35f3235b2d06660 | 8↔9 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| a68983209cf9be1d330445e969360a745e259f53a4f0932ff1aee48eed9d848e | 6↔7 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| a6aa7e20fdd07cbfa2ec1ad71f87f9fe0e07ba5f2206d225152ba9d690211226 | 1↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| a7cc1224a9cd1ad9bff70fbf8fe2fc61f641fb969abd81f8574427e2cd692282 | 2↔4 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| a8408fc18fab36606f8f8c187975ad360197dd110052c2cdae344e96182e57e5 | 8↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| a850a419f594bd8232d7a532a011d95de102fff08972bf11d98db15a9d279715 | 9↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| a8b4b39fef8b337fcd37f535559d751d47666d626d36969b75ab262f18065a47 | 3↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| a9acf07e73c418b4849999b196a76c0df6e2696eb204926b0c32b19d3a87a0b1 | 2↔21 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| aa302aae46c3929c787d2f20f25400de9f3e6be67f99326397c8383317332d0a | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个 问题” / 0 | True / 1 |
| aa5190c85b4bade754550904b2c78d0a4eceafd1108bee11a956f1ec910b0abe | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| aa671e87f91a2f7312389dff45f2cf72d999f70bfa1ebc27c7abb9081ed4d832 | 17↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| aae944d32750fc9d74f87dcb790dfabd561ff9dc376e6f7027069dd0891c266a | 2↔10 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 艺术基金会 ↔ N/A /  | False / N/A |
| ab630d3819b9190e405488dc071b746dcab80b0b4dba72fc4dcab037ba4204a3 | 6↔9 | 创意力量 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| abce9631ecfe5b0d473551b5bd0759bc2ca0325cfc8025907a75dba821e0f08e | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| ace7a908ccc744c93dd7e4f446ed2575a523eaeca93dcc7414fa342ab9a43142 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个 问题 / 0 | True / 1 |
| ae350fdd198d602426819c218e09f65c63c246552956b17acc9bcadef4d358ad | 19↔20 | 圣路易斯莎士比亚戏剧节 ↔ 圣路易斯莎士比亚戏剧节 / 1 | 圣路易斯莎士比亚戏剧节 ↔ N/A /  | False / N/A |
| aea551baef034db37b0d365e5ac01df1ff4925b86501abda1c3e924e1290363c | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| af9d9112c8b5c50371fae928226080c6a423fe5c961063693df7d0469d82ddde | 13↔21 | 美国国 家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 艺术基金会 ↔ N/A /  | False / N/A |
| afdb7449d65f89f8fab83ad15945b6263060a16bf7fcf93b2f4cbbd5b7a0335e | 4↔8 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| afe4d4e81a89952e16319513fb98cbce06faba22cbf4e671a0dd39c9cb277e67 | 12↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ 问出那个 问题 / 0 | True / 0 |
| b01e625d0b80c64f20c6ff131b391fa9ede5b0aeeeb36bdfcc1682ae710fa2c6 | 16↔19 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| b11d8cdabd91452e9ef3db8a0e38c34b0f03880dd202e92e3db6b54eb9cebcfa | 2↔5 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺 术基金会 / 0 | True / 0 |
| b23a5ceae4a06467ad87f7daf8fa77b6d421479ff64cc1790776691b28de7978 | 8↔13 | 艺术基金 ↔ 美国国 家艺术基金会 / 0 | N/A ↔ 艺术基金会 /  | False / N/A |
| b24027d2c552ca7a2ad4c162a97dcfa73d4ff6109d70f8f9f91e7f487d0b5409 | 2↔4 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| b296653143e799be785f42a169ceadd60a9f4d16ebd9903ba4b73a01c562989c | 2↔8 | 美国国家艺术基金会 ↔ 艺术基金 / 0 | N/A ↔ N/A /  | False / N/A |
| b2e9bb00601417f8599f7bec9893feb205cf301f8ad499c2e94aaacd991ab534 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| b323fa7a272982508bfeadcb3ca9d860f9df4adc53ad84e9153f764c6c8f480f | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个问 题” / 0 | True / 1 |
| b3ad7352107e3afdb9302195cf6bc5e9180272ac63d8c50c3c0eccb06a837689 | 17↔21 | “创意联结” ↔ “创意联结” / 1 | “创意联结” ↔ “创意联结” / 1 | True / 0 |
| b3e5a836dced113049c9c32a02282a7ee76fa312e4b218023d2abf338f947cb5 | 6↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| b488244db6f13a7f480a086700a5c2213ac6e0b4393c28cd9075e07f89fc148e | 10↔23 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | N/A ↔ 美国国家艺术基金会 /  | False / N/A |
| b4b23f7259173df222268a6bb292bd3234787df5b0c9838313a54675a3f38c45 | 8↔21 | 艺术基金 ↔ 美 国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| b5b99843e414eda66daf3c0e254d1a2694e96a1fd5a67cb744492be2c42742e5 | 8↔16 | 艺术基金会 ↔ 艺术基金会 / 1 | N/A ↔ N/A /  | False / N/A |
| b62833a0c13af869ceaea6d8dbabf0534c94c25740da074b41d023a9c24e6d11 | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| b6349f91c824dda07aafab4ccfc12cca81f6864e474937a98f84d27f6b6da0e4 | 12↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| b7a2f4b67db9a672c060ed79dda2ba7ac3e9ef0ba34d21e31ca8db65881b3975 | 5↔9 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| b853117c53d119a75c126f51878c894ae3a61ceeb0faf64718588a254b9c66c9 | 9↔13 | 创意力量 ↔ “创意力量”计划 / 0 | “创意力量”的面具制作项目 ↔ “创意力量”计划 / 0 | True / 0 |
| b956d66dc86cee0eebd5083b18dae4803172dc73c9e4756a63afe42062e43899 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| b9b617d986a49fb5d941682049c13b7ec4188d1842f591ff0a6d9b444b51b837 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个 问题” ↔ “问出那个问题” / 0 | True / 1 |
| b9d03c301b2af07d01f2afe07e14e2a17af6b8c171c7c7c0939fe774e9ff4c73 | 2↔12 | 问出那个问题 ↔ 问出那个问题 / 1 | 问出那个问题 ↔ 问出那个问题 / 1 | True / 0 |
| ba0060d0a0032369d801ff15103b9140b991df95b53c2ddf7c80921e2f7eda34 | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| ba76b3bb80f4c0d7b57d163bba02608bd56dec5cdf04edbc65f3f9527fea207e | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| ba7bca93318aace1fe0e4c97bac42d42879ad03d1099a79e7d29178c9552f3de | 2↔9 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| bcf278e718d612dc5c64b3c5686411f98a80ff9bf1d5dc243bb5273d908a698d | 5↔6 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / 0 |
| bd05267dbf07f207e5c5b8d00a8717f3d864a22cd7c7d4765815d37e026d532a | 5↔19 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| bd4a8c7362b0c83f9872db6bd1f91b72d9f36b483ba6859e843a293b22291314 | 4↔9 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| bd8a0db39de0e3a056cd2e5cc538fdc1c6f43bb1c8214b8a50770670b436925e | 1↔5 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | True / 0 |
| bd8f210d369cfa2c1bb8047aa9a671545bdea16ad0cdba45317644919fa0eb16 | 4↔9 | 该计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| be1cbe2fee2d465395cc148c8e98fd61dab50db250c9d541321ee57dc3291708 | 16↔17 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| be7ec34ca483de4cfe0d5177cf7943358365c7e8abbad49d6a0083274179f812 | 12↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问 题” / 0 | True / 0 |
| bf39e6275986118296833253b56ffa741313f96f0e8181d46f7664ecc580f0d5 | 5↔17 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| bfe681adeeb293ffde53369aaf563a3ea0483b3f15304eb84cadfecad59a5ead | 16↔17 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| c02feabb19d6abb587fe6d017b4915633debb0fc94aa32eff66c1e88b610d7e6 | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 艺术基金会 ↔ N/A /  | False / N/A |
| c04c678b66a9a2b715df722dd70dcae9b34612c853347f8275c5cdb4713511fa | 3↔5 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ 创意力量音乐治疗项目 / 0 | True / 1 |
| c12f33d7f167819a13a4a85750014ee23e1becec9c9a795933a3cd4cf697cf36 | 1↔4 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | True / 0 |
| c2b4e2dee6b74524022f1dc6884ee17b3374c362a90483f13663ce37241ad0f7 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| c2d6f4ba4550ca1f74a46d25076bc0f73ac4652ab82d98c3edaf33cc4c4cb979 | 2↔5 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ 创意力量音乐治疗项目 / 0 | True / 0 |
| c36f3d9d8f2ea7669c057634cc406fcb23213fbdc83f3dd0975b84e5437292c9 | 4↔9 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| c385d2c71e4df361a2408f7d62a007ad416e0606fee89c51ce09a406121a1e2e | 3↔9 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| c3c1c4f5ec3ba61df8e6bc17df576aaa81765396f990c35ee96dd0a0263f7a2d | 12↔19 | 美国国家艺术 基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| c3f781d5738831f98970739551164b14730bfa7c36cd90a1d6a5d52aafb68b1d | 2↔4 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | 美国国家艺术基金 会 ↔ 美国国家艺 术基金会 / 0 | True / 0 |
| c4010051cd11ba35ae2dbcbae50dfd2cc296538d62f0d9a837b8b58d87cbdafb | 12↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| c4288486a64ae48ac4db39439104f4d349a3ee2bc2bbe311293c53b22f5668c2 | 13↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个 问题” / 0 | True / 0 |
| c4400c23279c9202288c7ad599cd814ab18444b377691ea09ce9a054b556dbf0 | 4↔5 | 回响之乐 ↔ 回响之乐 / 1 | 回响之乐 ↔ 回响之乐 / 1 | True / 0 |
| c4538c415453278aa132e1a74208092b070bc626e42433ea4dc7c2ac555db142 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| c539541681b7ce7bd2ca24b0c55f311f9ba2f536b080cc283d9c4654a7a35487 | 19↔20 | 圣路易斯莎士比亚戏剧节 ↔ 圣路易斯莎士比亚戏剧节 / 1 | 圣路易斯莎士比亚戏剧节 ↔ N/A /  | False / N/A |
| c610bcdc2f5863ba43a78eba7d9914430f34b78ed79a526fed3fe91de4d135f9 | 9↔13 | 创意力量计划 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| c638fca39c5b741a955ca696711459c96d1c3f042b518e5688d03935f5624f5b | 4↔16 | 美国国家艺 术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| c67d0d9a9f7be970d398d4942760460a1a63ffb781d5a87acee9ed8a7f607104 | 8↔10 | 艺术基金会 ↔ 美国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| c7aa98e2dfbfe4675ab92bfff81a09cabd95a68ea9178e03ce650fb77cbd8ecd | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| c82d1282c725fe158bf35c5aeb523939c430a5f26ed473270e295aa158450c91 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个 问题” ↔ 问出那个问题 / 0 | True / 1 |
| c83a549ce5d9bc565501e47b5efd7c797dbb076b13a9d98c3734c51a37cc62cd | 4↔5 | 美国国家艺 术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺 术基金会 / 1 | True / -1 |
| c8fe5da9966632b85b5f528b3492597a10e5847203f270508fa1848684fea88b | 2↔4 | “创意力量”计划 ↔ 该计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| c9161c2fe645ebcc59cabbcfe3db8c77bdc92a8b8ec0c6d7d013649203199444 | 13↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| c91c4b5aa01cdf75332f6b0c13e43eb8899493f6bae9a36ac45cc8059dd5b249 | 3↔5 | 社区连接项目 ↔ 社区连接 / 0 | “社区联结”项目 ↔ 退伍军人社区联 结项目 / 0 | True / 0 |
| c9ac671cc80a6381e34553d20bb9dcfedba9354b890a1d8367fde36bd0c04af2 | 5↔6 | “创意力量”计划 ↔ 创意力量 / 0 | 创意力量音乐治疗项目 ↔ “创意力量”计划 / 0 | True / 0 |
| cc2216df9de99dc3291a0af68d2ae4a0f871f20e67d2c93be7162fa8442c8725 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| ccfbf356a2a8bdab47bad8434939d98de9ba7003c7ea3277ea77e14a18d449b8 | 16↔18 | “音乐即良药” ↔ “音乐即良药” / 1 | N/A ↔ “音乐即良药” /  | False / N/A |
| ccfc7d974df04abceecf4ada9ea9b0d3a36de576b31c0b4ccb1469565ea479eb | 8↔23 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | N/A ↔ 美国国家艺术基金会 /  | False / N/A |
| cd497636d492df11fed1365c93e6e88747e49a4a4542e3664d9cef7554b40f5a | 16↔17 | “音乐即良药” ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| cd5162574f4f10fb350d906bb64c3c816f73a358042c5d48e983273ad7451a67 | 19↔20 | 圣路易斯莎士比亚戏剧节 ↔ N/A /  | 圣路易斯莎士比亚戏剧节 ↔ N/A /  | False / N/A |
| cd90e9bd10cf04598308deaeaf9e1cfb0dd19d84292c1c4f3c406d19c2782c6b | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| cd9797ec5fa58465f868350bfd25c20de3cbceedcefed4f2e88e4f7f0e1ec4e1 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| cdca1637d8c58baabc15e1ae10697ad8d981a6ea5ddaa71eb62e204a3d42a8c7 | 6↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| ce0d5ec2c2b3b52f30a640174c75b8969b0dc3e626074ae149e24ab3162a58c0 | 4↔17 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| ce8c20d75600cdc4af7bb2fc8f674c6dda51cb19ad7f882e88c63901c948550a | 17↔18 | N/A ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| cea9538fb505f56a9ca3914a69c25738f29c40005d8c0164fd600799aeb1d3a8 | 2↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| cf1b204d63616c05738802d3e4c12007ecd082c08f527cd4e0023fc23dca29b9 | 8↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| cfa51ccde8d0eb8c20b4c095aaae1b8f589ecce2d5cd0e335cb47130ecb2cabc | 1↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| cfff55551b4b41a6b56dba889622b86a5f6cd72f424bc7b3878047e85c12be88 | 16↔17 | “音乐即良药” ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| d0037cd24e362557d9a88fb3389257ca95008e54bc6d877832e0f3c5adfd163d | 8↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| d0a8ec4a61e50e765956156d993e3eed45b2a53432820d5f7ae9db4769ba1dcf | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| d11a6826587a06f84989f50fde91a8286cc6d55a2aa9bacafb45cfd081c30af5 | 1↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| d150163dc9e007a0330d7c8df6a7c9ecf83ed47ee64d99d799d210041f97cfa7 | 7↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| d193605098081fd1c1f92e55f4b5e0051416e4335bad2b26b0b86ccba569f72c | 2↔23 | 美国国家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | N/A ↔ 美国国家艺术基金会 /  | False / N/A |
| d261437c8e74055c5e9ec439fbf3cdd924cec58b11a8f8850781d4f1200db1f1 | 4↔19 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| d2a134d970355ac3d836cce128eaec1b830bed903f036a30b7907d47cc5b7a75 | 2↔6 | 创意力量 ↔ 创意力量 / 1 | 创意力量 ↔ “创意力量”计划 / 0 | True / 1 |
| d391eb1cbe2254b9aec5b0a81f588f078e61ab39c6fa756ffd4b662002ed753b | 12↔15 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| d3aedd763c4a6bc88987bed72c1c191fafd1ec996c0251d2301314ea952e5f7c | 2↔9 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| d426353604aeb34f36baf25da200e36b9115686c435a823c7884b35ee70116fe | 6↔9 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”的面具制作项目 / 0 | True / 0 |
| d443820a99177b058644b513c2bad1b3d6810aa44afcfbd83c6354d7c87cbdb7 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| d6691567d17bca96466068754d0809c6ea43c5943dbe2f76f6aa9b318e13f958 | 9↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| d67e8e89c38919155a8b60b682831347c25a72bf8afa8c62d863181498664efd | 2↔18 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ N/A /  | False / N/A |
| d6fe67321f0017a79a4d2e2a804ff96bea7d54bc25b7e90fad4f48b1223fa94f | 2↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ 问出那个 问题 / 0 | True / 0 |
| d7142faa79d7b344c6121a04dd04a5722d89db856e95d9da3e5a8446b51c4e46 | 4↔5 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / 0 |
| d778f7db5be45e7b3973a3023302dd40f01a0fc3133fcbf5c2d5626a42d01f6f | 8↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| d7b6ba06b5a421d2ba37105952054bbdf181fd8c8e12d7337c69661eb42c857f | 4↔5 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / 0 |
| d7dc15aa023eddb147c875be03effae4c6fbab34d6171143002172bc66fb7ccb | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| d850c2bf7af3efa479108f2b99408b6f40d6755d1ce5b1c943b87b3ef0066bae | 16↔24 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| d86f871aff63277f8c9957f370a67d4dda5e8a8e1260a0a19e88441c71f40164 | 2↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| d8b996db76f566f4bbccaa82c1593d86b6998c541443914cea32fc20335b63f2 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ 问出那个问题 / 0 | True / 1 |
| d90ee4be7c467428431223b6a91cc8660ade5fb5d3075dc66bdf1309bca99c2b | 4↔6 | “社区联结”项目 ↔ “社区联结”项目 / 1 | “社区联结”项 目 ↔ “社区联结”项目 / 0 | True / 1 |
| d958af3b542e20a5f0a5da56e0efae63537ceed45665f2de9bf8795ee7f38a7b | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| d983732bc9d6d05ab5e3dfa06de55175245f3d0de2b8782c942844c8b21babbf | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| d9a9af2ad0016541b8ca7f911296f802c39709b66dc7b121bcc66f31d0d18c59 | 2↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| d9fea4a42ab06337232c3ee87d3ca710c260748265c26b2ab77ff24bb0f5f766 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| da522304800ea3a2d3e5c5fb272d8181e939db2a0c0c40b2300111ed7c7066ce | 4↔24 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| da77f4d053ff999b5866ddeefd0b8a5f0d3c152fe276286bcb8fbf2ab27414f8 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| dc74cede3255510a7dfa7245ff1963287da86d30f67950ca119b1a3f0f5bb276 | 12↔13 | 问出那个问题 ↔ 问出那个问题 / 1 | 问出那个问题 ↔ 问出那个问题 / 1 | True / 0 |
| dd24ca893ed35386097b903f87559efb3b4fdaad3cd80d68ba29c70e05a4e60d | 6↔13 | 创意力量 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| ddc249e88962b5528815f3479109dd76b93363742f3a214536b7ad4ff7c764f7 | 2↔5 | 社区连接项目 ↔ “社区联结”项目 / 0 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / -1 |
| deb59c9f4f28818346e1c0196adbd64ae1a0e8b18fc423cef2ab45d756adcc1b | 13↔14 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问 题” / 0 | True / 0 |
| e0616035071f3a1f11cd5722dcefb283e7c894790286dfa7db1e59c210f6b862 | 12↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| e0c08609d069e0db32fa44c31c8529230c6f03f4daeff9c718af98fe48a847a8 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ 问出那个问题 / 0 | True / 1 |
| e0d47f22fd45f7f97f6ee8cf1f983c5eed98b2aaf8ef2f94bd06f0f4dc2514a1 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个 问题 / 0 | True / 1 |
| e23c091a2460084bab947635414d8111805a1ad588a8843228b07f43150a099b | 16↔18 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ N/A /  | False / N/A |
| e26f62a5ccdbec2eb9ae3739ad39e6a9d400f7e40d746702dc063e1627cdec2d | 4↔12 | 美国国家艺 术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| e3172089d0a1097af6d5be8fdfbbdf31f1b9629a642bcce78914df9be8517a18 | 6↔7 | 创意力量 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| e377ac8222b4fb53df2d72570e25c1437581530bbc167d583a0c7307bd3cf42b | 4↔5 | 恒久之声 ↔ 恒久之声 / 1 | 恒久之声 ↔ 恒久之声乐队 / 0 | True / 1 |
| e4878d0368d3ab5cc946bfc917778e31720fd68481d99293161c230248801bbb | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| e51e9e67df66c676451f6c22fcd55219436a3b9784b770f12bc17a013e1cc416 | 12↔13 | “问出那个问题” ↔ 问出那个问题 / 0 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 0 |
| e5e5c57c97001c3911c0cfc9f09dae08099f4a2ec51c81f8c4af563e40ecccd1 | 2↔7 | 灾害救援中的艺术与文化 ↔ 灾害救援中的艺术与文化 / 1 | 灾害救援中的艺术与文化 ↔ 灾害救援中的艺术与文化 / 1 | True / 0 |
| e6369a38e8f728575637aec825c76f527542e0e6215e1a625289d2919bdb1933 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | 问出那个 问题 ↔ “问出那个问题” / 0 | True / 1 |
| e64434071a12561cb3dbd8e8b2f6cf67491bc50280b4b4e812d32dabbbe73c90 | 10↔21 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | N/A ↔ N/A /  | False / N/A |
| e6c1e30114c4cac3e2da9f96a0cefb2c10ca8e11a80ff7a76f7337ad82d1998f | 9↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| e850de3190e5acc5befb7e9fe296d2ab8df6f66bd5af922c7c03b8afae959684 | 12↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| e9020f32d151766b5b36a4e2023d0858878eaade90b177a5a2d86693cec85ad3 | 2↔18 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ “音乐即良药” / 0 | False / N/A |
| e9231beb7433e0bd6c45901d30123b671fc0455ae9d4f8afb364e2b7d893df14 | 4↔6 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| e9b11195c48811e9021d1b1a21780402e51a98ed7e18132ccc5e1e0a8500f6b2 | 8↔16 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / -1 |
| e9d406e32fbbe54db4db9e9c692d7ab923dd1c25793c69e34e91cc2f04061a9d | 3↔4 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| ea0d309ef13ccb07935510afa1fb095d3d94d059bae373a02338a90b6e093aa7 | 12↔13 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| eaeff713a8f31e86a2f6c937cd8f06f66eac2dd01bff3ecfee42f21cdbb2ce45 | 2↔4 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| eb2318d230e4b8c44a5c16e4b94bfeb980223e52ab1f3ca83e62db7e9ff84c63 | 1↔17 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| ebccf2f888e4ccd19e2a4c945e5748e8bec4cda27df2fc85cbdbcf9538383e5e | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| ebd21c8fb209e2c69894dc21cc2a8d99be2ffe1a06c81c01d764237d1c8aadde | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问 题” / 0 | True / 1 |
| ecd36bfc4cfd2695a2c65a7a0f9cd74537ed65ee6d5daa55233b1358fc907b84 | 19↔20 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | “街头莎士比亚”项目 ↔ “街头莎士比亚”项目 / 1 | True / 0 |
| ed7616b5212ba4204d179b13c9b3b8209233bce2a5ef7ecf3089f502e5ef4739 | 12↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| ede1e1814cdaed43d80e026233ade627df8a8b5453a103f3a30619b110a4ac92 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问 题” ↔ “问出那个问题” / 0 | True / 1 |
| ee321efcbef7756cf86aa9d070d4d8ac7c458b603c6a2f363f33b6d3a5ab4837 | 5↔8 | 美 国国家艺术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| ef5a82e083c50f7840c310f65d966ba77224efcefb21fa4c7637058b6166075d | 3↔4 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| f0377a4586b33be226dbb25da1f13fe7f35816cca826db05eb5a2a39f712d661 | 4↔6 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| f06435dd7c14902cc279473e60ef5c8fcd9f9270e203af3bd36c842ebd68d9ff | 1↔12 | 美国国家艺术基金会 ↔ 美国国家艺术 基金会 / 0 | 美国国家艺术基金会 ↔ 美国国家艺术基金 会 / 0 | True / 0 |
| f0b1b185448b2b3ec0c3c7cd6f9ec96e6acd6e0db80502f4b8ae07895dbc2784 | 1↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| f28000e4b31b3003469b1acc1cf323a58aa6d5dad9ea5f3fa87f460a5a85df1d | 2↔6 | 创意力量 ↔ “创意力量”计划 / 0 | 创意力量 ↔ “创意力量”计划 / 0 | True / 0 |
| f29cb9b7db935a71cf26c7eb35831daad0b7fafc81bc8a8924fce0a069011541 | 2↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |
| f2aa0f47797bedee2d8526f60fd1e49a79d1f3442882a62e44416613d4472cd7 | 13↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| f30ca49899a39e7053877c2f2bf62dda9c491e5adaa9a7e292aa5c340bf2fa1e | 17↔18 | N/A ↔ N/A /  | N/A ↔ N/A /  | False / N/A |
| f34cab9c639e70d4237e20654531b0f38b93d360efe7547483849b2b578df4e3 | 4↔6 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| f38a1bf1a8428a10526925f7acded4f7f46249cd73a6a1f14f2bc892cf3f750a | 2↔17 | 音乐即良药 ↔ N/A /  | 音乐即良药 ↔ “音乐即良药” / 0 | False / N/A |
| f3963357505aeee930838d1ecac88fab08fc62f916b1b775c661c1b4d3fb9522 | 2↔4 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| f4523343b4d178c4ca5c1bc5f8d1f3658cff8659169d531d1b8640f4daecb367 | 3↔6 | “创意力量”计划 ↔ 创意力量 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| f536ea8ec138ba39f4e100667966d23e0561b6bcede88d58b5d86ead5e8dcff7 | 9↔16 | 创意力量计划 ↔ “创意力量”计划 / 0 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 0 |
| f543f0c685e86b1d3302f342d49ecb7c7da7563c5ebb376dfe1b0fc52a6708cf | 12↔14 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| f58aa9b299ccb8f16ea0f92c58720eabed0e7352b37aef805a6bc960eab00c7d | 16↔18 | “音乐即良药” ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| f5c92edeed65f3b01fd1ed75e5a7d8c2aaa2a636ddb11294888b801f6fdcff52 | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| f61ed1ff1ff81019115cdc8a3d301e30196baf76f7bd6035414c872b5df9d3d0 | 4↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| f65e4308a313746c0def73b4fe5d846e6c9e7f582abef167e8c512786e57553a | 17↔18 | N/A ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| f687efb4447d1e8313c69924b6bddee73077844c1cc292888feb53fa87c7922c | 16↔18 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| f7283a53d43e4ef3945cc191bff656fd654c2eeedabe65dc86709d4dadbe601b | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ 问出那个问题 / 0 | True / 1 |
| f77945274840d7504660a1183b3a56f80e32054d6b3e4765fbf8951bd0a2d42b | 2↔19 | 以戏剧弥合城乡鸿沟 ↔ “以戏剧弥合城乡鸿沟” / 0 | “以戏剧弥合城乡鸿沟” ↔ 以戏剧弥合城乡鸿沟 / 0 | True / 0 |
| f78ae918b779d23ccc01e9ce37d773cbfd7b3642ee0f0dea2ed9020069fbc70c | 2↔18 | 音乐即良药 ↔ “音乐即良药” / 0 | 音乐即良药 ↔ “音乐即良药” / 0 | True / 0 |
| f7ee1b372c96088b059b268cfb4e9ea82050163a7abe81dc7922ef86439e2925 | 5↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | 创意力量音乐治疗项目 ↔ “创意力量”计划 / 0 | True / 1 |
| f84e5390da8c0a86381641a11954ecc89cbc6aaa7fcf7c993d3d2d741d5ee143 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| f8c64e84664555d0ef68d200a2cd26debb8f4cd3bc3e3b7f66b5a47c19a77d2c | 13↔23 | 美国国 家艺术基金会 ↔ 美国国家艺 术基金会 / 0 | 艺术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| f90933456ffb929a37d0e13599e347acf1a6341d9977202d8794f1716e97aa93 | 1↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| f937a7b0aec53c9bd154130f8ad2488da95f31d917713e32dbe964115f4f0ae9 | 14↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| f994906a928651fc921b4a2ad664601bb3da6b87c2066584391d63c6d961d6d9 | 8↔23 | 艺术基金会 ↔ 美国国家艺 术基金会 / 0 | N/A ↔ 美国国家艺术基金会 /  | False / N/A |
| fa6f1437b51297c47c8b8e9fc12c0368de8a001c6e8ebf4ac916fd4a5ec8db06 | 7↔9 | “创意力量”计划 ↔ 创意力量计划 / 0 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / -1 |
| fa93738783ac5f8e0ca53e2cd50387e90c19e5d2f04db7dc17936044b1a85b97 | 4↔8 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | 美国国家艺 术基金会 ↔ 美国国家艺术基金会 / 0 | True / 0 |
| faa96917cb9edc295f7b7fa0d326c890f2ed7d26c58376d4edc3a6f1cfad91f6 | 8↔19 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| fafa556076e8bc2d5ca08b2a476f7c027972ad98881b8aeb151bb52d71fadc01 | 13↔16 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”合作伙伴关系 / 0 | True / 1 |
| fb88fedb944a704b418b5015f38d99b848ff7026d22a744906ec8db2032017dd | 2↔13 | 问出那个问题 ↔ “问出那个问题” / 0 | 问出那个问题 ↔ “问出那个问题” / 0 | True / 0 |
| fb9d6114a28d79123b145e2046e37ac18aefcc1f7717ad634bf3686452deaea2 | 13↔15 | “问出那个问题” ↔ “问出那个问题” / 1 | “问出那个问题” ↔ “问出那个问题” / 1 | True / 0 |
| fc1f14d6d16380f91f2cc5747914ea0a03cbb0a41208f3d178ddf6f10ef7fd7b | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| fc9f393e092264b35cf3851437ffc86dc3db134e12c3d9c1e9116ce374b4a5f7 | 8↔24 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | True / 0 |
| fcc7f442416e15a1d2ffe3ab678243b4c60a274b29f146c7b0342382ec4629ba | 16↔17 | 音乐 即良药 ↔ N/A /  | “音乐即良药” ↔ “音乐即良药” / 1 | False / N/A |
| fe15e7e67d0125528a74f7591e16a03fd7e60c758d9cde6e5ed081eddb127deb | 19↔20 | 圣路易斯莎士比亚戏剧节 ↔ 圣路易斯莎士比亚戏剧节 / 1 | 圣路易斯莎士比亚戏剧节 ↔ 圣路易斯莎士比亚戏剧节 / 1 | True / 0 |
| fe2443d51c5ef49f51d868d882903549ed4e25d507dccacc1c39b8adb40d7b07 | 7↔13 | “创意力量”计划 ↔ “创意力量”计划 / 1 | “创意力量”计划 ↔ “创意力量”计划 / 1 | True / 0 |
| ff219db666026acb1e4e2f9868fd2c54fe1b3ad278178abbdd4b2aecbc6255c7 | 2↔21 | 美国国家艺术基金会 ↔ 美 国国家艺术基金会 / 0 | 艺术基金会 ↔ N/A /  | False / N/A |
| ff2a3ec4ea4bf4bd434c2214cca916857aeb635f488250f4299dfb5f19fecdad | 2↔3 | 社区连接项目 ↔ 社区连接项目 / 1 | “社区联结”项目 ↔ “社区联结”项目 / 1 | True / 0 |
| ff3741b5cb53c41da53fd928ebbe18984df33fda22902dc87dfbcaa5c6433eca | 16↔17 | “音乐即良药” ↔ N/A /  | N/A ↔ “音乐即良药” /  | False / N/A |
| ffd635fd78772411ef3895cd51bbe813d901b306502215307fcfe390c8999688 | 2↔8 | 美国国家艺术基金会 ↔ 美国国家艺术基金会 / 1 | 美国国家艺术基金 会 ↔ 美国国家艺术基金会 / 0 | True / 1 |

## Project decisions, trace, and baseline capability boundary

The project audit covers 37 term decisions, 24 page-kind decisions, and 1 drop-cap decision. Item/status counts are `{('DECISION_FILE', 'IDENTITY_PASS'): 1, ('DROP_CAP', 'APPLIED'): 1, ('PAGE_KIND', 'NON_COMPLIANT'): 24, ('TERM_OCCURRENCE', 'FINAL_COMPLIANT'): 96, ('TERM_OCCURRENCE', 'NOT_SCORABLE'): 3, ('TERM_OCCURRENCE', 'OMITTED'): 10, ('TERM_OCCURRENCE', 'SEMANTIC_VARIANT'): 25, ('TERM_OCCURRENCE', 'STRICT_COMPLIANT'): 9, ('TERM_OCCURRENCE', 'WRONG_TRANSLATION'): 1}`.

ArticleIR/owner flow, classification, chain conservation, typography, drop-cap, repair, and HITL handlers ran for the project. The baseline has no same-contract sidecars for these operands; each handler therefore records `N_A_UNSUPPORTED`, never a synthetic zero.

Decision detail: [decision_audit_NEA.md](../project/term_audit/decision_audit_NEA.md). Project trace families remain under `../project/project_trace/`.

## Atomic paired metric summary

| metric | unit | status | project n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |
|---|---|---|---|---|---:|---:|---:|---:|
| conservation.fixed_asset_presence | matched_fixed_element | SCORED | 47/48/0.979167 | 47/48/0.979167 | 48 | 0 | 0/48/0 | 1 |
| layout.fixed_asset_position | matched_fixed_element | SCORED | 47/48/0.979167 | 47/48/0.979167 | 48 | 0 | 0/48/0 | 1 |
| layout.fixed_image_iou | matched_fixed_element | SCORED | 47/48/0.979167 | 47/48/0.979167 | 48 | 0 | 0/48/0 | 1 |
| layout.reference_free_alignment | page | SCORED | 0.059464/24/0.002478 | 0.060327/24/0.002514 | 24 | -0.000036 | 14/0/10 | 1 |
| layout.reference_free_overlap | page | SCORED | 9.847523/24/0.410313 | 9.896043/24/0.412335 | 24 | -0.002022 | 11/2/11 | 1 |
| ltcr.cross_page | cross_page_occurrence_pair | SCORED | 245/416/0.588942 | 199/416/0.478365 | 416 | 0.110577 | 96/270/50 | 1 |
| mqm.same_seam.adequacy | project_defined_chain | SCORED | 60/17/3.529412 | 51/17/3 | 17 | 0.529412 | 8/8/1 | 1 |
| mqm.same_seam.boundary_break | project_defined_chain | SCORED | 1/17/0.058824 | 5/17/0.294118 | 17 | -0.235294 | 5/11/1 | 1 |
| mqm.same_seam.coherence | project_defined_chain | SCORED | 65/17/3.823529 | 56/17/3.294118 | 17 | 0.529412 | 6/9/2 | 1 |
| mqm.same_seam.duplication | project_defined_chain | SCORED | 0/17/0 | 1/17/0.058824 | 17 | -0.058824 | 1/16/0 | 1 |
| mqm.same_seam.fluency | project_defined_chain | SCORED | 56/17/3.294118 | 47/17/2.764706 | 17 | 0.529412 | 10/6/1 | 1 |
| mqm.same_seam.omission | project_defined_chain | SCORED | 3/17/0.176471 | 3/17/0.176471 | 17 | 0 | 2/13/2 | 1 |
| mqm.same_seam.penalty | project_defined_chain | SCORED | 33/17/1.941176 | 52/17/3.058824 | 17 | -1.117647 | 11/2/4 | 1 |
| term.final_strict_compliance | source_occurrence | SCORED | 96/144/0.666667 | 92/144/0.638889 | 144 | 0.027778 | 22/104/18 | 1 |
| term.loader_delivery | source_occurrence | SCORED | 144/144/1 | 144/144/1 | 144 | 0 | 0/144/0 | 1 |
| term.prompt_delivery | source_occurrence | SCORED | 137/144/0.951389 | 76/144/0.527778 | 144 | 0.423611 | 63/79/2 | 1 |
| term.raw_strict_compliance | source_occurrence | SCORED | 100/144/0.694444 | 60/144/0.416667 | 144 | 0.277778 | 44/96/4 | 1 |
| text_layer.searchable | page | SCORED | 24/24/1 | 24/24/1 | 24 | 0 | 0/24/0 | 1 |
| text_layer.selectable | page | SCORED | 24/24/1 | 24/24/1 | 24 | 0 | 0/24/0 | 1 |
| project_trace.article_flow.placement_success | project_specific_item | N_A_UNSUPPORTED | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.article_ir.owner_coverage | project_specific_item | N_A_UNSUPPORTED | 0.864865/1/0.864865 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.article_ir.reference_integrity | project_specific_item | N_A_UNSUPPORTED | 0/1/0 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.chain.completeness | project_specific_item | N_A_UNSUPPORTED | 17/17/1 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.chain.ordinary_exclusion | project_specific_item | N_A_UNSUPPORTED | 17/17/1 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.chain.refill_coverage | project_specific_item | N_A_UNSUPPORTED | 17/17/1 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.chain.single_request | project_specific_item | N_A_UNSUPPORTED | 17/17/1 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.classification.element_coverage | project_specific_item | N_A_UNSUPPORTED | 0.797521/1/0.797521 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.classification.page_kind_decision_agreement | project_specific_item | N_A_UNSUPPORTED | 0.458333/1/0.458333 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.drop_cap.structural_compliance | project_specific_item | N_A_UNSUPPORTED | 0/1/0 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.repair.accepted_action_effectiveness | project_specific_item | N_A_UNSUPPORTED | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.repair.issue_reduction | project_specific_item | N_A_UNSUPPORTED | 0/1/0 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.repair.reference_integrity | project_specific_item | N_A_UNSUPPORTED | 1/1/1 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.terms.decision_delivery | project_specific_item | N_A_UNSUPPORTED | 37/37/1 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.terms.final_strict | project_specific_item | N_A_UNSUPPORTED | 18/37/0.486486 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.terms.occurrence_prompt_delivery | project_specific_item | N_A_UNSUPPORTED | 32.856548/37/0.888015 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.terms.raw_strict | project_specific_item | N_A_UNSUPPORTED | 16/37/0.432432 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.typography.body_indent_application | project_specific_item | N_A_UNSUPPORTED | 0.676829/1/0.676829 | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |
| project_trace.typography.title_typeset_success | project_specific_item | N_A_UNSUPPORTED | 0/0/N/A | N/A/N/A/N/A | 0 | N/A | 0/0/0 | N/A |

All scores above are recomputed directly from their page, fixed-element, project-chain, source-occurrence, or cross-page-pair units. No document mean is averaged a second time.

## Pathologies, failures, and typed N/A

- `project` / `metric` / `page:2:images` / `N_A_NO_CASE`: source page has no fixed image
- `project` / `metric` / `page:2:images` / `N_A_NO_CASE`: source page has no fixed image
- `project` / `metric` / `page:2:images` / `N_A_NO_CASE`: source page has no fixed image
- `project` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no formula or placeholder case
- `project` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no determinable reading-order edge
- `project` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no unique primary-grid case
- `project` / `metric` / `term:001` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:004` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:004` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:007` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:007` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:013` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:013` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:014` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:014` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:015` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:015` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:016` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:016` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:019` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:019` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:020` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:020` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:021` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:021` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:022` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:022` / `N_A_NO_CASE`: no eligible reliable occurrence pair
- `project` / `metric` / `term:029` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:029` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:030` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:030` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:031` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:031` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:032` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:032` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:034` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:034` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:035` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:035` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:036` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `term:036` / `NOT_EVALUABLE`: no reliable occurrence translation mapping
- `project` / `metric` / `chain-257dae8de5c4e4f9e2b2168868affef74a12d5e46ec300834302d7bbb614001a` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-257dae8de5c4e4f9e2b2168868affef74a12d5e46ec300834302d7bbb614001a` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-0b0923bd56360e9c323b46c50d901c41aa49eeffc722b9db2e2c0f7f7d8d49c9` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-0b0923bd56360e9c323b46c50d901c41aa49eeffc722b9db2e2c0f7f7d8d49c9` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-2fdc629098b368a5549ad774712af197e48445ad1aaf933d2d06a399b54bbbed` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-2fdc629098b368a5549ad774712af197e48445ad1aaf933d2d06a399b54bbbed` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-d7eee1f105d83605302706302bf8a96ab7992de655d20ab2ae2f8ca0a5f91f6a` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-d7eee1f105d83605302706302bf8a96ab7992de655d20ab2ae2f8ca0a5f91f6a` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-cee67ed82f1902147461cbbf88523769893ad8e6d89ac63126d1f0af21fb27c5` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-cee67ed82f1902147461cbbf88523769893ad8e6d89ac63126d1f0af21fb27c5` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-5b61c9f8fababd00f6d52830567454b6787821946ee810f6c961ce0f62e22c54` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-5b61c9f8fababd00f6d52830567454b6787821946ee810f6c961ce0f62e22c54` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-e9df4006e7543f7a50df338d87ac80b8a848e8c530b2ac37874e2dcaa800d71a` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-e9df4006e7543f7a50df338d87ac80b8a848e8c530b2ac37874e2dcaa800d71a` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-0a2c12f301122f78d1b583a00ed1cd9d21ca6b5b480c4cdbe7cc71002f89c379` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-0a2c12f301122f78d1b583a00ed1cd9d21ca6b5b480c4cdbe7cc71002f89c379` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-a47d7d2949be642bb824fa9a5a2ecb33d3115537a97cf38085ac8d2c088f7a2b` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-a47d7d2949be642bb824fa9a5a2ecb33d3115537a97cf38085ac8d2c088f7a2b` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-60c7c6b8065abaa82becb26ae3c287991d18b8f2a4cd2e7db29e6bb54559d13d` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-60c7c6b8065abaa82becb26ae3c287991d18b8f2a4cd2e7db29e6bb54559d13d` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-2bbdc953fbc4b766ffd1abe7d02ca401e8f9d13f69130429e764829cee423115` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-2bbdc953fbc4b766ffd1abe7d02ca401e8f9d13f69130429e764829cee423115` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-a2dfe7b1673ed9bb3308adfae222146bbbfe278e487bd4b708dc031bea48e6eb` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-a2dfe7b1673ed9bb3308adfae222146bbbfe278e487bd4b708dc031bea48e6eb` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-11095848ce6be16ea04f7eb6805587030ebe593a05bdc3af55bd167cfbdda8b1` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-11095848ce6be16ea04f7eb6805587030ebe593a05bdc3af55bd167cfbdda8b1` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-03064cfdadb201d93a832312a1b969565ac95b576cd78b234f6078bc17ab5118` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-03064cfdadb201d93a832312a1b969565ac95b576cd78b234f6078bc17ab5118` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-eb1d23f68c9d8b04778b054b61c8c292f904037c22d504551c8e5c2ba7c4122a` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-eb1d23f68c9d8b04778b054b61c8c292f904037c22d504551c8e5c2ba7c4122a` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-7bdc6c860676fc978e143641be404fc18259d0ff4c233a23f43bdc525cd31385` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-7bdc6c860676fc978e143641be404fc18259d0ff4c233a23f43bdc525cd31385` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `chain-9756deab099cfad427514ec31b973c5f1b22acb62cb22723b61e80a284a848b5` / `NOT_EVALUABLE`: tracking does not uniquely map all seam members
- `project` / `metric` / `chain-9756deab099cfad427514ec31b973c5f1b22acb62cb22723b61e80a284a848b5` / `NOT_EVALUABLE`: final boundary break cannot be uniquely determined
- `project` / `metric` / `document` / `N_A_NO_CASE`: no article-flow segment or placement was present
- `project` / `metric` / `document` / `N_A_NO_CASE`: no title/heading typeset case
- `project` / `metric` / `document` / `N_A_NO_CASE`: no repair action was accepted
- `project` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p1#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p1#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p10#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p10#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p10#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p10#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p10#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p10#6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p11#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p11#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p11#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p11#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p12#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p12#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#0` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p13#8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p14#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p14#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p14#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p14#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p14#9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p15#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p15#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p16#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p16#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p16#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p17#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p17#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p17#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p17#6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p17#9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p19#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p19#6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p2#8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p20#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p20#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p20#8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p21#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p21#7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p22#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p22#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p22#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p22#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p23#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p23#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p23#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p3#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p3#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p3#6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p3#7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p4#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p4#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p5#7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p5#8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p6#2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p6#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p7#0` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p7#1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p8#3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p8#4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `page-kind:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `toc-page` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `p16#5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p1:The Healing Power of the Arts->“艺术的疗愈力量”:p1:term_adoption:The Healing Power of the Arts->“艺术的疗愈力量”:p1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:A Public Health and Art Initiative to Help Prevent Suicide->“一项助力预防自杀的公共卫生与艺术倡议”:p2:term_adoption:A Public Health and Art Initiative to Help Prevent Suicide->“一项助力预防自杀的公共卫生与艺术倡议”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:Advancing Recovery->“推进复原”:p2:term_adoption:Advancing Recovery->“推进复原”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:Ask the Question->“问出那个问题”:p2:term_adoption:Ask the Question->“问出那个问题”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:Bridging the Urban-Rural Divide through Theater->“以戏剧弥合城乡鸿沟”:p2:term_adoption:Bridging the Urban-Rural Divide through Theater->“以戏剧弥合城乡鸿沟”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:Community Connections->“社区联结”项目:p2:term_adoption:Community Connections->“社区联结”项目:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:Music as Medicine->“音乐即良药”:p2:term_adoption:Music as Medicine->“音乐即良药”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:Only Connect->“唯有联结”:p2:term_adoption:Only Connect->“唯有联结”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:The Arts and Culture in Disaster Relief->“灾害救援中的艺术与文化”:p2:term_adoption:The Arts and Culture in Disaster Relief->“灾害救援中的艺术与文化”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p2:The Power of Music in a Healthcare Setting->“医疗环境中的音乐力量”:p2:term_adoption:The Power of Music in a Healthcare Setting->“医疗环境中的音乐力量”:p2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p6:clinic-to-community continuum->临床到社区连续服务体系:p6:term_adoption:clinic-to-community continuum->临床到社区连续服务体系:p6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p7:The Arts and Culture in Disaster Relief->“灾害救援中的艺术与文化”:p7:term_adoption:The Arts and Culture in Disaster Relief->“灾害救援中的艺术与文化”:p7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p9:Creative Forces->“创意力量”计划:p9:term_adoption:Creative Forces->“创意力量”计划:p9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `instruction_compliance:p19:Shakespeare Festival St. Louis->圣路易斯莎士比亚戏剧节:p19:term_adoption:Shakespeare Festival St. Louis->圣路易斯莎士比亚戏剧节:p19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `fragment_cluster:p12:p12#5+p12#6+p12#7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `fragment_cluster:p13:p13#11+p13#12+p13#13+p13#14+p13#15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `fragment_cluster:p2:p2#37+p2#38+p2#39+p2#40+p2#41` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `text_figure_overlap:p17:p17#9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `text_figure_overlap:p19:p19#6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:001` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:002` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:003` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:005` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:006` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:007` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:010` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:013` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:016` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:017` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:019` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:020` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:023` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:026` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:027` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:028` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:029` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:030` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:031` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:032` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:033` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:034` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:035` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:036` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `project` / `metric` / `term:037` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:2:images` / `N_A_NO_CASE`: source page has no fixed image
- `baseline` / `metric` / `page:2:images` / `N_A_NO_CASE`: source page has no fixed image
- `baseline` / `metric` / `page:2:images` / `N_A_NO_CASE`: source page has no fixed image
- `baseline` / `metric` / `tracking` / `N_A_UNSUPPORTED`: upstream tracking sidecar is absent
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no formula or placeholder case
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no determinable reading-order edge
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no unique primary-grid case
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no human glossary term
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no human glossary term
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no human glossary term
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no human glossary term
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no human glossary term
- `baseline` / `metric` / `document` / `N_A_NO_CASE`: source lock declares no human glossary term
- `baseline` / `metric` / `document` / `N_A_UNSUPPORTED`: baseline has no same-contract project sidecar operand
- `baseline` / `metric` / `document` / `N_A_UNSUPPORTED`: baseline has no same-contract project sidecar operand
- `baseline` / `metric` / `document` / `N_A_UNSUPPORTED`: baseline has no same-contract project sidecar operand
- `baseline` / `metric` / `document` / `N_A_UNSUPPORTED`: baseline has no same-contract project sidecar operand
- `baseline` / `metric` / `document` / `N_A_UNSUPPORTED`: baseline has no same-contract project sidecar operand
- `baseline` / `metric` / `document` / `N_A_UNSUPPORTED`: baseline has no same-contract project sidecar operand
- `baseline` / `metric` / `document` / `N_A_UNSUPPORTED`: baseline has no same-contract project sidecar operand
- `baseline` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:1` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:2` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:3` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:4` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:5` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:6` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:7` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:8` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:9` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:10` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:11` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:12` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:13` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:14` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:15` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:16` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:17` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:18` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:19` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:20` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:21` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:22` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:23` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `metric` / `page:24` / `N_A_EXCLUDED_BY_PLAN`: visual review excluded by rebaseline plan
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f9375426b44d:occurrence:0002` / `NOT_SCORABLE`: NOT_SCORABLE
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:69d4aed651f7:occurrence:0001` / `NOT_SCORABLE`: NOT_SCORABLE
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:10a95d89d768:occurrence:0004` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:10a95d89d768:occurrence:0004` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f9375426b44d:occurrence:0003` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f9375426b44d:occurrence:0004` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f9375426b44d:occurrence:0005` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f9375426b44d:occurrence:0006` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f9375426b44d:occurrence:0008` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0003` / `NOT_SCORABLE`: NOT_SCORABLE
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0004` / `OMITTED`: OMITTED
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0005` / `OMITTED`: OMITTED
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0006` / `OMITTED`: OMITTED
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0007` / `OMITTED`: OMITTED
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0007` / `NOT_SCORABLE`: NOT_SCORABLE
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0008` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0008` / `NOT_SCORABLE`: NOT_SCORABLE
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0009` / `OMITTED`: OMITTED
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0010` / `OMITTED`: OMITTED
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0011` / `OMITTED`: OMITTED
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0013` / `OMITTED`: OMITTED
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0013` / `NOT_SCORABLE`: NOT_SCORABLE
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0014` / `OMITTED`: OMITTED
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:bd95d4746c6d:occurrence:0014` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0002` / `OMITTED`: OMITTED
- `project` / `term_alignment` / `term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0004` / `OMITTED`: OMITTED
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0004` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f0d959d49bac:occurrence:0005` / `NOT_SCORABLE`: NOT_SCORABLE
- `baseline` / `term_alignment` / `term:NEA_Arts-whole-en:f9375426b44d:occurrence:0009` / `NOT_SCORABLE`: NOT_SCORABLE

The complete machine-readable list, including project-only baseline N/A rows, is [failures_and_na.csv](failures_and_na.csv). Pathological pages and terms can be located from the per-page defect columns, MQM error blocks, non-strict occurrence rows, and LTCR pair rows above.
