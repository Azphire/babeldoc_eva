# baseline vs NUCLEAR MQM v2 同接缝配对比较

- prompt v2 SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f`
- selected model: `gpt-5.6-luna`
- model parameters: `{'max_completion_tokens': 1200, 'max_retries': 0, 'reasoning_effort': 'medium'}`
- chains (C): 14
- members (M): 28
- scoring coverage: 13/14
- baseline mapping coverage: 27/28

- paired scoring coverage: 13/14

| document | chains | metric | baseline | NUCLEAR | delta | winner |
|---|---:|---|---:|---:|---:|---|
| nuclear-fuel-cycle-bulletin-zh | 13 | adequacy | 3.153846 | 3.461538 | 0.307692 | NUCLEAR |
| nuclear-fuel-cycle-bulletin-zh | 13 | boundary_break | 0.230769 | 0.000000 | -0.230769 | NUCLEAR |
| nuclear-fuel-cycle-bulletin-zh | 13 | coherence | 3.230769 | 3.923077 | 0.692308 | NUCLEAR |
| nuclear-fuel-cycle-bulletin-zh | 13 | duplication | 0.076923 | 0.000000 | -0.076923 | NUCLEAR |
| nuclear-fuel-cycle-bulletin-zh | 13 | fluency | 3.076923 | 3.384615 | 0.307692 | NUCLEAR |
| nuclear-fuel-cycle-bulletin-zh | 13 | omission | 0.307692 | 0.307692 | 0.000000 | TIE |
| nuclear-fuel-cycle-bulletin-zh | 13 | penalty | 2.923077 | 1.153846 | -1.769231 | NUCLEAR |
| ALL | 13 | adequacy | 3.153846 | 3.461538 | 0.307692 | NUCLEAR |
| ALL | 13 | boundary_break | 0.230769 | 0.000000 | -0.230769 | NUCLEAR |
| ALL | 13 | coherence | 3.230769 | 3.923077 | 0.692308 | NUCLEAR |
| ALL | 13 | duplication | 0.076923 | 0.000000 | -0.076923 | NUCLEAR |
| ALL | 13 | fluency | 3.076923 | 3.384615 | 0.307692 | NUCLEAR |
| ALL | 13 | omission | 0.307692 | 0.307692 | 0.000000 | TIE |
| ALL | 13 | penalty | 2.923077 | 1.153846 | -1.769231 | NUCLEAR |

### nuclear-fuel-cycle-bulletin-zh / chain-cee67ed82f1902147461cbbf88523769893ad8e6d89ac63126d1f0af21fb27c5 / column

Source refs: p8#3 → p8#4

原文：

> 人工智能正越来越多地应用于燃料 工程领域,涵盖燃料设计、运行和制造。 核心应用场景包括:堆芯设计优化、燃料性能模拟、核电厂一回路水池辐射预 测分析以及乏燃料池图谱自动化生成。 在制造方面,人工智能可支持工艺过程 模拟、视觉检查和预测性质量管理;同 时也有助于材料发现、实验设计、数据 管理及人员培训。

baseline 拼接译文：

> Artificial intelligence is increasingly being applied in the field of fuel engineering, covering fuel design, operation, and manufacturing. Core application scenarios include: core design optimization, fuel performance simulation, radiation prediction analysis of the primary circuit water pool in nuclear power plants, and automated generation of spent fuel pool maps. In manufacturing, artificial intelligence can support process simulation, visual inspection, and predictive quality management; it also aids in material discovery, experimental design, data management, and personnel training.

NUCLEAR 拼接译文：

> Artificial intelligence is increasingly being applied in the field of fuel engineering, covering fuel design, operation, and manufacturing. Core application scenarios include: core design optimization, fuel performance simulation, radiation prediction analysis of the primary circuit water pool in nuclear power plants, and spent fuel pool mapping automation. In manufacturing, artificial intelligence can support process simulation, visual inspection, and predictive quality management; it also aids in material discovery, experimental design, data management, and staff training.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 3 | -1 |
| fluency | 4 | 3 | -1 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 1 | 1 |
| omission | 0 | 1 | 1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-2e159ededb5742069c9e0ce54fc89b2fcd29189c1adff51207c7bba306e7f95c / page

Source refs: p10#9 → p11#1

原文：

> 全球范围内正在开发各种基于高丰 度低浓铀的燃料,包括快堆燃料以及三结构各向同性(TRISO)颗粒燃料 — 后 者 由 封 装 在 罂 粟 籽 大 小 颗 粒 中 的 铀 构 成。三结构各向同性燃料虽早在数十年 前便已构想,但尚未实现大规模商业部 署,其结构异常坚固。它们可承受高达 1700°C 的温度,在提升反应堆安全裕 度的同时,还能促进高效的高温运行。

baseline 拼接译文：

> Various fuels based on high-density low enriched uranium (LEU) are being developed globally, including fast reactor fuels and TRISO. TRISO (Tristructural-Isotropic) particle fuel is composed of uranium encapsulated in particles the size of poppy seeds. Although TRISO fuel was conceptualized decades ago, it has not yet been deployed on a large commercial scale, and its structure is exceptionally robust. They can withstand temperatures of up to 1700°C, enhancing reactor safety margins while also promoting efficient high-temperature operation.

NUCLEAR 拼接译文：

> Various fuels based on high-assay low-enriched uranium are being developed globally, including fast reactor fuel and TRISO particle fuel — the latter consists of uranium encapsulated in particles the size of poppy seeds. Although TRISO fuel was conceptualized decades ago, it has not yet been deployed commercially on a large scale, due to its exceptionally robust structure. They can withstand temperatures of up to 1700°C, enhancing reactor safety margins while also promoting efficient high-temperature operation.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 2 | -1 |
| fluency | 3 | 3 | 0 |
| coherence | 3 | 3 | 0 |
| penalty | 6 | 5 | -1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-f43acaf2934cbf674a409e3daad952012f6e457170fe4d40697a59bd5b9aba0c / column

Source refs: p12#8 → p12#9

原文：

> 目前轻水堆燃料的燃耗水平通常为 每吨铀约 {v1}吉瓦・日(衡量燃料在 必须更换前可提取能量多少的指标)。“使 用‘低浓铀 {v2}’燃料,尤其是与耐事故 结 合 使 用 时, 可 显 著 提 升 轻 水 堆 的 性能。”原子能机构燃料工程和燃料循环 设施技术负责人 Anzhelika Khaperskaia 表示 ,“它能够让现有反应堆在不进行实 物改造的前提下,实现更高效的运行。”

baseline 拼接译文：

> Currently, the burnup level of light water reactor fuel is typically about {v1} gigawatt-days per ton of uranium (a measure of how much energy can be extracted from the fuel before it must be replaced). "Using 'low enriched uranium {v2}' fuel, especially in combination with accident-tolerant features, can significantly enhance the performance of light water reactors. IAEA fuel engineering and fuel cycle facilities technology head Anzhelika Khaperskaia stated, "It allows existing reactors to operate more efficiently without physical modifications."

NUCLEAR 拼接译文：

> Currently, the burnup level of light water reactor fuel is typically around {v1} gigawatt-days per ton of uranium (a measure of how much energy can be extracted from the fuel before it needs to be replaced). "Using 'low enriched uranium (LEU) {v2}' fuel, especially when combined with accident-tolerant technologies, can significantly enhance the performance of light water reactors," said Anzhelika Khaperskaia, head of fuel engineering and fuel cycle facilities technology at the IAEA. "It allows existing reactors to operate more efficiently without physical modifications."

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 2 | 4 | 2 |
| coherence | 2 | 4 | 2 |
| penalty | 6 | 0 | -6 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### nuclear-fuel-cycle-bulletin-zh / chain-78e1aee64cc5e533da8b3f1c4df851c240f1e3c2d563690d9f9cbb62a7a01dc0 / column

Source refs: p17#4 → p17#5

原文：

> 加拿大已成功推进全球最全面、以征得同意为基础的选址流程之一。该国 核废物管理组织采用适应性分阶段管理 方案,将成熟可靠的技术设计与依托公 众参与和持续学习的决策相结合。经过 多年技术研究以及与属地社区的协作沟 通后,核废物管理组织于 {v1}年选定 瓦比贡湖奥吉布瓦族 - 伊格纳斯地区作 为地质处置设施的场址。

baseline 拼接译文：

> Canada has successfully advanced the world's most comprehensive, consent-based site selection process. The country's nuclear waste management organization employs an adaptive phased management approach, combining mature and reliable technology designs with decision-making that relies on public participation and continuous learning. After years of technical research and collaboration with local communities, the nuclear waste management organization selected the Wabigoon Lake Ojibway - Ignace area as the site for the geological disposal facility in {v1}.

NUCLEAR 拼接译文：

> Canada has successfully advanced one of the most comprehensive, consent-based site selection processes in the world. The country's nuclear waste management organization employs an adaptive phased management approach, combining mature and reliable technology designs with decision-making that relies on public participation and continuous learning. After years of technical research and collaboration with the local community, the nuclear waste management organization selected the Wabigoon Lake Ojibway - Ignace area as the site for the geological disposal facility in {v1}.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 0 | -1 |
| omission | 1 | 0 | -1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-ee64c068dae515fd9920f2dd2e4784c65e32e1f226f7fac0b8ba574fb7a78f50 / column

Source refs: p20#8 → p20#9

原文：

> “通过与塞罗索莱铀矿项目附近社 区的接触,我们了解到他们主要担心的 是潜在的环境影响,特别是对水资源的 影响。”阿根廷国家原子能委员会高级顾问 Luis Lopez 表示,“他们还强调, 需要清晰的信息以及培训和能力建设机 会, 以帮 助 他们 获 得胜 任 技术 工 作的 资格。”

baseline 拼接译文：

> Through our engagement with the communities near the Cerro Solo uranium mining project, we learned that their main concern is the potential environmental impact, particularly on water resources." A senior official from the Argentine National Atomic Energy Commission stated. Consultant Luis Lopez noted, "They also emphasized the need for clear information, as well as training and capacity-building opportunities, to help them qualify for competent technical work."

NUCLEAR 拼接译文：

> Through engagement with the communities near the Cerro Solo uranium mining project, we learned that their primary concern is the potential environmental impacts, particularly on water resources. Luis Lopez, a senior advisor at the Argentine National Atomic Energy Commission, stated, "They also emphasized the need for clear information as well as training and capacity-building opportunities to help them qualify for competent technical work."

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 4 | 2 |
| fluency | 2 | 3 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 6 | 1 | -5 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### nuclear-fuel-cycle-bulletin-zh / chain-82e2b7d47bcc4b687d8d6624536bb0158ad216d1a5a4641437ec28315423f79b / column

Source refs: p21#3 → p21#4

原文：

> 原子能机构通过其技术合作计划和 评审工作组访问等方式,支持利益相关 方参与的能力建设。原子能机构定期举 办“核利益相关方参与短训班”,并提 供“核电计划利益相关方参与咨询服务”, 帮助各国评估和加强其参与工作。此外,原子能机构还为全球核设施属地社区提 供年度对话与交流平台。

baseline 拼接译文：

> The IAEA supports capacity building for stakeholder engagement through its technical cooperation programs and review missions. The IAEA regularly conducts "short training courses on stakeholder engagement in nuclear matters" and offers "consulting services for stakeholder engagement in nuclear power programs" to help countries assess and strengthen their engagement efforts. In addition, the IAEA also provides an annual dialogue and exchange platform for local communities around global nuclear facilities.

NUCLEAR 拼接译文：

> The IAEA supports capacity building for stakeholder engagement through its technical cooperation programs and review group visits. The IAEA regularly holds a "nuclear stakeholder engagement short course" and provides "nuclear power program stakeholder engagement consulting services" to assist countries in assessing and enhancing their engagement efforts. Additionally, the IAEA offers an annual dialogue and communication platform for local communities of nuclear facilities worldwide.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 3 | 0 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 2 | 1 |
| omission | 0 | 1 | 1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-53a70103ae6a6fac928a0d9c159653737640579a548c19fb28976af47f689ada / column

Source refs: p22#8 → p22#9

原文：

> 根据原子能机构核燃料循环设施事 件报告系统收集的数据,人为因素(例 如操作员失误和违反操作规程)是导致事件的最大原因。这突出表明需要更加 重视运行人员的培训和资质。

baseline 拼接译文：

> According to data collected from the IAEA nuclear fuel cycle facilities incident reporting system, human factors (such as operator errors and violations of operating procedures) are the primary causes of incidents. This highlights the need for greater emphasis on the training and qualifications of operating personnel.

NUCLEAR 拼接译文：

> According to data collected from the IAEA nuclear fuel cycle facilities incident reporting system, human factors (such as operator errors and violations of operating procedures) are the primary causes of incidents. This highlights the need for greater emphasis on the training and qualifications of operating personnel.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 0 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-6e33045db1188ed9bd84afc070630ea0430bdfa577fd4db9b924d4d39850c217 / column

Source refs: p24#8 → p24#9

原文：

> 附加议定书并非独立文件,而是保 障协定的议定书,它为原子能机构提供 额外的核查工具,包括更广泛地接触场所和一国核燃料循环信息。如果全面保 障协定和附加议定书生效并得到执行, 原子能机构就能够对这些国家得出“所 有核材料仍然用于和平活动”的结论, 即所谓的“更广泛的结论”。

baseline 拼接译文：

> The Additional Protocol is not an independent document, but rather a protocol to the safeguards agreement. It provides the IAEA with additional verification tools, including broader access to facilities. If the comprehensive safeguards agreement and the Additional Protocol are in effect and implemented, the IAEA can conclude that "all nuclear material is still used for peaceful activities" in these countries, known as the "broader conclusion."

NUCLEAR 拼接译文：

> The Additional Protocol (AP) is not an independent document but rather a protocol to the safeguards agreement. It provides the IAEA with additional verification tools, including broader access to locations and information regarding a country's nuclear fuel cycle. If the comprehensive safeguards agreement and the Additional Protocol are implemented and enforced, the IAEA will be able to conclude that "all nuclear material is still used for peaceful activities" in these countries, known as the "broader conclusion."

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 3 | 0 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 1 | 1 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-6a3aa01c02421e0cedb10c8cd7eb3cc2d332e2fe5b9148adc300a7f3379cef0d / page

Source refs: p24#13 → p25#1

原文：

> “铀被提取和处理后,得到的产物 ‘黄饼’在某些情况下,其化学形态已 相当接近用于核燃料制造或浓缩的铀。” 原 子 能 机 构 高 级 保 障 视 察 员 Bruno Chesnay 指出,“将铀矿纳入申报和接 触过程框架内,使核材料在核燃料循环 的最早期阶段就处于原子能机构保障范 围内。”

baseline 拼接译文：

> “After uranium is extracted and processed, the resulting product, 'yellowcake', in some cases has a chemical form that is quite close to the uranium used for nuclear fuel manufacturing or enrichment.” IAEA senior safeguards inspector <style id='1'>Bruno</style> nuclear fuel cycle

NUCLEAR 拼接译文：

> After uranium is extracted and processed, the resulting product, 'Yellowcake,' in some cases has a chemical form that is quite close to uranium used for nuclear fuel fabrication or enrichment. Bruno Chesnay, a senior inspector with the IAEA, pointed out that incorporating uranium mining into the declaration and engagement process framework places nuclear material under IAEA safeguards at the earliest stages of the nuclear fuel cycle.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 3 | 1 |
| fluency | 1 | 3 | 2 |
| coherence | 1 | 4 | 3 |
| penalty | 10 | 1 | -9 |
| omission | 1 | 0 | -1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### nuclear-fuel-cycle-bulletin-zh / chain-467f697b96286070ceba644c6db909989e63b302f42a185506916a7755713782 / column

Source refs: p25#3 → p25#4

原文：

> “当一国决定缔结附加议定书时, 它就要承担一套扩展了的规定。”原子 能机构法律官员 Fatma Elif Aksoy 表示, “原子能机构为各国提供立法和监管援助, 以 帮 助 尽 可 能 顺 畅 地 执 行 附 加 议 定书。”

baseline 拼接译文：

> When a country decides to conclude the Additional Protocol (AP), it must undertake a set of expanded regulations,” said IAEA legal officer Fatma Elif Aksoy. “The IAEA provides legislative and regulatory assistance to help countries implement the Additional Protocol (AP) as smoothly as possible. Help to assist in executing the additional protocol as smoothly as possible.

NUCLEAR 拼接译文：

> When a country decides to conclude the Additional Protocol (AP), it must undertake a set of expanded regulations," stated IAEA legal officer Fatma Elif Aksoy. " The IAEA provides legislative and regulatory assistance to help countries implement the Additional Protocol (AP) as smoothly as possible."

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 2 | 3 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 5 | 1 | -4 |
| omission | 0 | 0 | 0 |
| duplication | 1 | 0 | -1 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-58a6817325a93042812a6596d935d67e1ecaab13fe2f521a2644aa9267424755 / column

Source refs: p26#9 → p26#10

原文：

> “采矿是一个高风险行业,因此我 们需要控制辐射照射,但也需要保护人 们免受其他风险的影响。铀矿开采行业 拥有一套成熟的辐射防护规程。如果这 些规程得到妥善执行,辐射照射的风险 实际上非常低。”更重大的职业危害包括在地下、极端温度中以及重型设备周 围作业。

baseline 拼接译文：

> Mining is a high-risk industry, so we need to control radiation exposure, but we also need to protect people from other risks. The uranium mining industry has a well-established set of radiation protection protocols. If these protocols are properly implemented, the risk of radiation exposure is actually very low. More significant occupational hazards include working underground, in extreme temperatures, and around heavy equipment.

NUCLEAR 拼接译文：

> Mining is a high-risk industry; therefore, we need to control radiation exposure while also protecting people from other risks. The uranium mining industry has a well-established set of radiation protection protocols. If these protocols are properly implemented, the risk of radiation exposure is actually very low. More significant occupational hazards include working underground, in extreme temperatures, and around heavy equipment.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 0 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-aefcd55a1d557cc857ccdc78adebb202a0eaaf83bca23c24f1662ee387feada9 / column

Source refs: p28#4 → p28#5

原文：

> “核电是兼顾独立性(即能源主权) 与脱碳(即碳中和)的关键。”法国总 统埃马纽埃尔·马克龙表示,“我们需要 继续调动这些资金,并持续吸引私人投 资。在这方面,我很高兴看到主要私营 投资者和大型国际基金正转向核能,因为它具有盈利性,但我认为我们需要加 大力度,促使银行和保险公司更多地投 资于核电。”

baseline 拼接译文：

> “Nuclear power is key to balancing independence (i.e., energy sovereignty) and decarbonization (i.e., carbon neutrality),” said French President Emmanuel Macron. “We need to continue mobilizing these funds and consistently attract private investment. In this regard, I am pleased to see major private investors and large international funds turning to nuclear energy because it is profitable, but I believe we need to intensify efforts to encourage banks and insurance companies to invest more in nuclear power.”

NUCLEAR 拼接译文：

> “Nuclear power is key to balancing independence (i.e., energy sovereignty) and decarbonization (i.e., carbon neutrality),” said French President Emmanuel Macron. “We need to continue mobilizing these funds and consistently attract private investment. In this regard, I am pleased to see major private investors and large international funds turning to nuclear energy, as it is profitable, but I believe we need to intensify efforts to encourage banks and insurance companies to invest more in nuclear power.”

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### nuclear-fuel-cycle-bulletin-zh / chain-aad1c6d04a08a506e686b315cfca004a19088d60a550d4ca62fbd56e996cd905 / column

Source refs: p32#3 → p32#4

原文：

> 会议还强调了安全的重要性以及将核能和 平利用与防止核材料滥用相协调的必要性。会 议提出了一系列建议,旨在加强原子能机构在 燃料循环领域、尤其是后端的作用,例如就技术和安全问题提供导则和建议。会议还呼吁加 强在燃料循环敏感领域的原子能机构保障体 系,并认识到引入补充现有国际保障的措施(例 如制定规范实物安保安排的公约)的重要性。

baseline 拼接译文：

> The conference also emphasized the importance of safety and the necessity of coordinating the use of nuclear energy with the prevention of the misuse of nuclear materials. It proposed a series of recommendations aimed at strengthening the role of the IAEA in the field of fuel cycle, particularly at the backend, such as providing guidelines and recommendations on technical and safety issues. The conference also called for strengthening the IAEA safeguards system in sensitive areas of the fuel cycle and recognized the importance of introducing measures to supplement existing international safeguards (such as developing a convention to standardize physical security arrangements).

NUCLEAR 拼接译文：

> The conference also emphasized the importance of safety and the necessity of coordinating the use of nuclear energy with the prevention of the misuse of nuclear materials. A series of recommendations were proposed to strengthen the role of the IAEA in the field of fuel cycle, particularly in the back end, such as providing guidelines and recommendations on technical and safety issues. The conference also called for strengthening the IAEA safeguards system in sensitive areas of the fuel cycle and recognized the importance of introducing measures to supplement existing international safeguards, such as establishing a convention to regulate physical security arrangements.

| metric | baseline | NUCLEAR | delta=NUCLEAR-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 3 | 0 |
| fluency | 4 | 3 | -1 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 2 | 1 |
| omission | 1 | 1 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |
