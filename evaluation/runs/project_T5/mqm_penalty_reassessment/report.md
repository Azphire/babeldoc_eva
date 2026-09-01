# T5 与 baseline MQM penalty 宽松口径人工复评

## 结论

按 46 个同接缝有效计分单元直接汇总，T5 与 baseline 的新 penalty 总和均为 **16**，平均均为 **0.348**。总量持平，但错误分布并不相同：T5 在英译中方向更好，baseline 在中译英方向更好。

本次只处罚会造成事实、对象、关系或技术含义误解的问题；自然程度、措辞偏好、轻微生硬、标点和不改变含义的格式/断句问题全部归零。完整口径见 `rubric.md`。

## 总体统计

| 版本 | 单元数 | penalty 总和 | 平均 penalty | 0 分单元 | minor | major | critical |
|---|---:|---:|---:|---:|---:|---:|---:|
| T5 | 46 | 16 | 0.348 | 38 (82.6%) | 6 | 2 | 0 |
| baseline | 46 | 16 | 0.348 | 34 (73.9%) | 11 | 1 | 0 |

逐接缝比较：T5 penalty 更低 **8** 项，baseline 更低 **5** 项，持平 **33** 项。
T5 的非零单元更少（8 对 12），但包含 2 个 major；baseline 只有 1 个 major，其余非零项均为 minor，因此两版 penalty 总量最终相同。

## 与原评分相比

| 版本 | 原有效单元 | 原 penalty 总和 | 原平均 | 新有效单元 | 新 penalty 总和 | 新平均 |
|---|---:|---:|---:|---:|---:|---:|
| T5 | 45 | 78 | 1.733 | 46 | 16 | 0.348 |
| baseline | 46 | 119 | 2.587 | 46 | 16 | 0.348 |

按 penalty 总和计，T5 减少 **62**（79.5%），baseline 减少 **103**（86.6%）。

说明：T5 原结果有 1 项 `INVALID_RESPONSE`，所以原平均按 45 个有效单元计算；本次已人工补评该项，新统计为 46/46。

## 按翻译方向

| 方向 | 接缝数 | T5 总和 | T5 平均 | baseline 总和 | baseline 平均 | baseline−T5 平均 |
|---|---:|---:|---:|---:|---:|---:|
| en-zh | 20 | 0 | 0.000 | 11 | 0.550 | +0.550 |
| zh-en | 26 | 16 | 0.615 | 5 | 0.192 | -0.423 |

`baseline−T5` 为正表示 T5 penalty 更低。方向差异很明显：英译中接缝上 T5 为 0，而中译英接缝的实质问题主要集中在 T5 的技术属性错接和跨文章错误拼接。

## 按语料

| 语料 | 方向 | 接缝数 | T5 总和 | T5 平均 | baseline 总和 | baseline 平均 | baseline−T5 |
|---|---|---:|---:|---:|---:|---:|---:|
| ABB-zh | zh-en | 2 | 6 | 3.000 | 1 | 0.500 | -2.500 |
| AramcoWorld-en-v2 | en-zh | 4 | 0 | 0.000 | 1 | 0.250 | +0.250 |
| Courier-en | en-zh | 13 | 0 | 0.000 | 10 | 0.769 | +0.769 |
| Courier-zh | zh-en | 13 | 9 | 0.692 | 4 | 0.308 | -0.385 |
| FD-en-v2 | en-zh | 3 | 0 | 0.000 | 0 | 0.000 | +0.000 |
| ITU-zh | zh-en | 1 | 0 | 0.000 | 0 | 0.000 | +0.000 |
| WIPO-zh | zh-en | 2 | 0 | 0.000 | 0 | 0.000 | +0.000 |
| bull-zh | zh-en | 5 | 1 | 0.200 | 0 | 0.000 | -0.200 |
| fd-zh | zh-en | 3 | 0 | 0.000 | 0 | 0.000 | +0.000 |

## 保留 penalty 的逐项依据

| 语料 | chain | 版本 | penalty | 等级 | 理由 |
|---|---|---|---:|---|---|
| ABB-zh | `chain-095b1aa7f1e19057e3dc9db59c95b21fd134530429301de9843d698a485b612e` | T5 | 5 | major | 把设备的低高度配置错误地接到主电机及 30–80 rpm 转速上，改变了关键技术属性的归属。 |
| ABB-zh | `chain-49a472b4f3e376de3009143504fc3b308a521d3ade4242b1289a2664b5d4efbe` | T5 | 1 | minor | 将电气语境中的“高压跳闸”译成 high-pressure trip，而非 high-voltage trip，局部技术含义有偏差。 |
| ABB-zh | `chain-49a472b4f3e376de3009143504fc3b308a521d3ade4242b1289a2664b5d4efbe` | baseline | 1 | minor | 将电气语境中的“高压跳闸”译成 high-pressure trip，而非 high-voltage trip，局部技术含义有偏差。 |
| AramcoWorld-en-v2 | `chain-c5ab439211e30c132149720a26b2d73967812e1f7fc8b9912798303fb4322465` | baseline | 1 | minor | 将 chilling analysis 译为“冷静分析”，把令人不寒而栗的评价改成冷静客观的评价，但不改变文章的核心论述。 |
| Courier-en | `chain-04ed20197273619151b4bbaf98a6e6b9d467e331b634a1bed2355ebc01bada18` | baseline | 1 | minor | 在正确表达“无需许可或分享利益”后，又增加了“与资源提供者合作”的孤立陈述，加入了源文没有的关系。 |
| Courier-en | `chain-08dfd19892f672418cfe178b1afd6904ba332acbafa924d494885dcd1a78369e` | baseline | 1 | minor | 把 IPBES 的“土著和地方知识技术支持单位”错接成“原住民和 IPBES 的地方知识技术支持单位”，局部改变机构从属关系。 |
| Courier-en | `chain-2094799736f4f390079e131da83f043e569d62fb85fe41ef6157afb43cdf3ebc` | baseline | 1 | minor | 列举传统知识适用领域时漏掉 water management；其余主旨仍完整，按局部信息损失计分。 |
| Courier-en | `chain-2a195b6b201c13fa3be4edc23e3fa9e0bb165e4b7714ef116010f779917c1d1c` | baseline | 1 | minor | 将所有参与者之间的一组对话拆成两组对话，局部改变参与关系，但计划目标仍可理解。 |
| Courier-en | `chain-bd3b8f5e21564575d76a923e2a3ea7214473fd6637fc1e84e9f46ccd08a3d3ec` | baseline | 1 | minor | 把“这种自我定义在任何科学教科书中都找不到”拆成“在别处找不到”及教科书片段，轻微扩大了断言范围。 |
| Courier-en | `chain-f437e8c32f8a034f0d3b2771bc25f8c7dd4ad804435735c25d936a546c76d099` | baseline | 5 | major | 源文说由该草制成的复合材料获得专利，译文却说草本身获得专利，改变了专利对象。 |
| Courier-zh | `chain-04ed20197273619151b4bbaf98a6e6b9d467e331b634a1bed2355ebc01bada18` | T5 | 1 | minor | 将“基于或衍生于生物多样性的相关产品”说成 resources，局部改变成为“遗传资源”的对象。 |
| Courier-zh | `chain-300805450f245c38d6cecdd52a35704ab4acb6aad6a3902ca7814cb0f0962f2e` | T5 | 1 | minor | one of which 的接法会让量子传感看起来是叠加或纠缠二者之一，而非直接利用二者的一项技术。 |
| Courier-zh | `chain-300805450f245c38d6cecdd52a35704ab4acb6aad6a3902ca7814cb0f0962f2e` | baseline | 1 | minor | 将“整个宇宙中最为普遍的现象”弱化为 one of the most common，局部改变原文的最高级断言。 |
| Courier-zh | `chain-3ffb19d62f1b0abd5a9c01c092276bd413f6e9e57eb0e01d9f3908ce252c68fa` | T5 | 1 | minor | 把已有固定英文术语 biopiracy 译为 biological plagiarism；定义内容仍准确，因此仅按局部术语偏差计分。 |
| Courier-zh | `chain-bd3b8f5e21564575d76a923e2a3ea7214473fd6637fc1e84e9f46ccd08a3d3ec` | baseline | 1 | minor | 末句把 Paumari 错写成 Pama，造成族群专名不一致；其余断句问题不另计。 |
| Courier-zh | `chain-e6d0216792c96b8e3784898c236dd4e2c9302916bd6dd7b4cec3c418e56cbb87` | T5 | 5 | major | 把源文中跨文章污染的片段强行合并为“该联盟在巴西成立以纪念量子力学百年”，建立了源文不支持的事件与因果关系。 |
| Courier-zh | `chain-e6d0216792c96b8e3784898c236dd4e2c9302916bd6dd7b4cec3c418e56cbb87` | baseline | 1 | minor | 源文在“巴西最古老的原……”处已截断，译文补成 Brazil's oldest indigenous group，加入了无法由可见源文确认的具体身份。 |
| Courier-zh | `chain-f437e8c32f8a034f0d3b2771bc25f8c7dd4ad804435735c25d936a546c76d099` | T5 | 1 | minor | 把固定术语 biopiracy 译为 biological plagiarism；后文事实与利益分享关系仍准确，因此不按 major 计。 |
| Courier-zh | `chain-f437e8c32f8a034f0d3b2771bc25f8c7dd4ad804435735c25d936a546c76d099` | baseline | 1 | minor | 将面向澳大利亚土著群体的培训教育资金写成与该群体“相关”的培训教育，轻微弱化了受益对象关系。 |
| bull-zh | `chain-db99e3f0b8af51486ffcc6a567182de88654146aefa9991358255cae2795ee26` | T5 | 1 | minor | 把“数据库记录丢失或被盗材料”接成“参与数据库记录材料”，局部改变了记录动作的主体。 |

## 产物说明

- `item_scores.jsonl`：92 条逐版本人工复评记录，包含完整源文、译文、原 penalty、新 penalty 与理由。
- `paired_items.csv`：46 条同接缝配对数据，可直接筛选或复算。
- `statistics.csv` / `statistics.json`：总体、方向、语料三级统计。
- `item_scores_detailed.md`：全部 46 组接缝的新旧 penalty 和逐版本判断。
- `decisions.json`：人工裁决源数据；`build_reassessment.py` 可从原始明细重新生成全部统计。
- `provenance.json`：输入文件与 SHA-256，确保本报告与原测评产物可追溯。
