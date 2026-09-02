# baseline vs NEA MQM v2 同接缝配对比较

- prompt v2 SHA-256: `a2fa7326ed8632a5c96389e9323a7d373a8505aff05ff3d70beb53a08a71433f`
- selected model: `gpt-5.6-luna`
- model parameters: `{'max_completion_tokens': 1200, 'max_retries': 0, 'reasoning_effort': 'medium'}`
- chains (C): 17
- members (M): 34
- scoring coverage: 17/17
- baseline mapping coverage: 34/34

- paired scoring coverage: 17/17

| document | chains | metric | baseline | NEA | delta | winner |
|---|---:|---|---:|---:|---:|---|
| NEA_Arts-whole-en | 17 | adequacy | 3.000000 | 3.529412 | 0.529412 | NEA |
| NEA_Arts-whole-en | 17 | boundary_break | 0.294118 | 0.058824 | -0.235294 | NEA |
| NEA_Arts-whole-en | 17 | coherence | 3.294118 | 3.823529 | 0.529412 | NEA |
| NEA_Arts-whole-en | 17 | duplication | 0.058824 | 0.000000 | -0.058824 | NEA |
| NEA_Arts-whole-en | 17 | fluency | 2.764706 | 3.294118 | 0.529412 | NEA |
| NEA_Arts-whole-en | 17 | omission | 0.176471 | 0.176471 | 0.000000 | TIE |
| NEA_Arts-whole-en | 17 | penalty | 3.058824 | 1.941176 | -1.117647 | NEA |
| ALL | 17 | adequacy | 3.000000 | 3.529412 | 0.529412 | NEA |
| ALL | 17 | boundary_break | 0.294118 | 0.058824 | -0.235294 | NEA |
| ALL | 17 | coherence | 3.294118 | 3.823529 | 0.529412 | NEA |
| ALL | 17 | duplication | 0.058824 | 0.000000 | -0.058824 | NEA |
| ALL | 17 | fluency | 2.764706 | 3.294118 | 0.529412 | NEA |
| ALL | 17 | omission | 0.176471 | 0.176471 | 0.000000 | TIE |
| ALL | 17 | penalty | 3.058824 | 1.941176 | -1.117647 | NEA |

### NEA_Arts-whole-en / chain-257dae8de5c4e4f9e2b2168868affef74a12d5e46ec300834302d7bbb614001a / column

Source refs: p3#3 → p3#4

原文：

> When retired Navy corpsman Jason Danley finished his tours of Iraq and Afghanistan, “It was really hard to find where I fit because it was almost like I didn’t relate to anybody anymore,” he remembered. “It made it very, very isolating. I just kind of combusted into myself.” Diagnosed with post-traumatic stress disorder (PTSD) and traumatic brain injury (TBI), he participated in music therapy as part of his treatment at Naval Medical Center San Diego, which not only helped him begin to process his painful experiences and rebuild his relationships, but revived a love of music that had become buried beneath the demands of military service, fatherhood, and marriage.

baseline 拼接译文：

> 当退役海军军医杰森·丹利完成在伊拉克和阿富汗的任务时，他回忆道：“我真的很难找到自己的位置，因为我几乎不再与任何人有联系了。”他说：“这让我感到非常孤立。我就像是自我爆炸了一样。”他被诊断为创伤后应激障碍（PTSD）和创伤性脑损伤，在经历了创伤性脑损伤（TBI）后，他在圣地亚哥海军医疗中心接受音乐治疗作为治疗的一部分，这不仅帮助他开始处理痛苦的经历和重建人际关系，还唤醒了他对音乐的热爱，这种热爱在军队服役、为人父和婚姻的压力下被埋没了。

NEA 拼接译文：

> 当退役海军军医杰森·丹利完成在伊拉克和阿富汗的服役时，他回忆道：“我真的很难找到自己的位置，因为我几乎无法再与任何人产生共鸣。”他说：“这让我感到非常孤立。我就像是自我爆炸了一样。”他被诊断为创伤后应激障碍（PTSD）和创伤性脑损伤（TBI），在圣地亚哥海军医疗中心接受治疗期间，他参与了音乐疗法，这不仅帮助他开始处理痛苦的经历和重建人际关系，还唤醒了他对音乐的热爱，这种热爱在军旅生活、为人父和婚姻的压力下几乎被埋没。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 4 | 2 |
| fluency | 2 | 3 | 1 |
| coherence | 3 | 4 | 1 |
| penalty | 6 | 1 | -5 |
| omission | 0 | 0 | 0 |
| duplication | 1 | 0 | -1 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-0b0923bd56360e9c323b46c50d901c41aa49eeffc722b9db2e2c0f7f7d8d49c9 / column

Source refs: p4#3 → p4#4

原文：

> But what happens after clinical treatment? Christina went into overdrive to fill her husband’s evenings and weekends with positive activities— everything from salsa to surf therapy. “I had to dig for it,” she said. “It wasn’t readily available for people that really needed it.”

baseline 拼接译文：

> 但是临床治疗后会发生什么呢？克里斯蒂娜全力以赴地为她丈夫的晚上和周末安排积极的活动——从萨尔萨舞到冲浪疗法，"我必须去挖掘它，"她说。"这对真正需要的人来说并不容易获得。"

NEA 拼接译文：

> 但临床治疗后会发生什么呢？克里斯蒂娜全力以赴地为她丈夫的晚上和周末安排积极的活动——从萨尔萨舞到冲浪疗法应有尽有。她说：“我不得不努力寻找这些活动。对于真正需要的人来说，这些活动并不容易获得。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 2 | 3 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 6 | 1 | -5 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### NEA_Arts-whole-en / chain-2fdc629098b368a5549ad774712af197e48445ad1aaf933d2d06a399b54bbbed / column

Source refs: p5#7 → p5#8

原文：

> The inaugural pop-up café was held in November at the Oceanside Library, and featured a drum circle, art-making activities for children and adults, and information about the six participating arts organizations, all of which were in attendance. Patients from the Creative Forces music therapy program at the Intrepid Spirit Center at Camp Pendleton and veterans of the Semper Sound Band came together to perform, and many of them shared stories about their personal journey with the audience.

baseline 拼接译文：

> 首个快闪咖啡馆于11月在海滨图书馆举行，活动包括鼓圈、儿童和成人的艺术创作活动，以及关于六个参与艺术组织的信息，所有组织均出席。来自彭德尔顿营地的创意力量音乐治疗项目的患者和恒久之声乐队的退伍军人聚集在一起表演，许多人与观众分享了他们个人旅程的故事。

NEA 拼接译文：

> 首届快闪咖啡馆于11月在海滨图书馆举行，活动包括鼓圈、儿童和成人的艺术创作活动，以及六个参与艺术组织的信息，所有组织均出席。来自彭德尔顿营无畏精神中心的“创意力量”音乐治疗项目的患者和恒久之声乐队的退伍军人齐聚一堂进行表演，许多人还与观众分享了他们个人旅程的故事。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 0 | -1 |
| omission | 1 | 0 | -1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-d7eee1f105d83605302706302bf8a96ab7992de655d20ab2ae2f8ca0a5f91f6a / column

Source refs: p6#2 → p6#3

原文：

> For Creative Forces music therapist Rebecca Vaudreuil, Tourtelot’s experience is indicative of why the cafés are such a critical step in the clinic-to-community continuum. “With traumatic brain injury and post-traumatic stress, there’s a lot of guilt and shame,” said Vaudreuil, who previously worked at the Intrepid Spirit Center at Camp Pendleton, and was instrumental in developing the Community Connections project. But through performance, “it no longer consumes their identity. It’s no longer a secret. You don’t have to be ashamed of it. Audiences are supportive of what the service members are presenting to them through creative expression of their stories.”

baseline 拼接译文：

> 对于“创意力量”计划的音乐治疗师丽贝卡·沃德鲁，图尔特洛特的经历表明，咖啡馆在临床到社区连续服务体系中是一个至关重要的步骤。沃德鲁曾在彭德尔顿营地的勇气精神中心工作，她说：“对于创伤性脑损伤和创伤后应激障碍，存在很多内疚和羞愧。”她在开发“社区联结”项目中发挥了重要作用。但通过表演，“这不再消耗他们的身份。这不再是一个秘密。你不必为此感到羞愧。观众支持服务成员通过创意表达他们的故事。”

NEA 拼接译文：

> 对于“创意力量”计划的音乐治疗师丽贝卡·沃德鲁伊尔来说，Tourtelot的经历表明了这些咖啡馆在临床到社区连续服务体系中为何如此重要。沃德鲁伊尔曾在彭德尔顿营的无畏精神中心工作，并在开发“社区联结”项目中发挥了重要作用。她说：“对于创伤性脑损伤和创伤后应激障碍，很多人会感到内疚和羞愧。但通过表演，这些不再吞噬他们的身份。这不再是一个秘密。你不必为此感到羞愧。观众支持服务成员通过创意表达他们的故事。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 3 | 0 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 1 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-cee67ed82f1902147461cbbf88523769893ad8e6d89ac63126d1f0af21fb27c5 / column

Source refs: p8#3 → p8#4

原文：

> Mathis had traveled to the U.S. Virgin Islands, as well as Puerto Rico, to facilitate the National Endowment for the Arts’ relief efforts following the devastating storms. It was part of the Arts Endowment’s long history of responding to natural and man-made disasters, and using the arts to promote healing following community trauma. After the 1995 Oklahoma City bombing, for example, the National Endowment for the Arts led design charrettes to create a memorial honoring the 168 men, women, and children who died in the attack. Following Hurricanes Katrina, Rita, and Wilma in 2005, the Arts Endowment invested $700,000 in support for the Gulf Coast’s emotional and physical recovery. And in 2017, the agency awarded emergency funding to the state arts agencies in Florida and Texas to re-grant to artists and organizations affected by Hurricanes Harvey and Irma. The NEA also sits on the steering committees of coalitions that help arts agencies both prepare for and respond to emergencies, including the National Coalition for Arts Preparedness and Emergency Response (NCAPER) and the Heritage Emergency National Task Force (HENTF).

baseline 拼接译文：

> 马蒂斯曾前往美属维尔京群岛和波多黎各，以促进美国国家艺术基金会在毁灭性风暴后的救援工作。这是美国国家艺术基金会在应对自然和人为灾害方面的悠久历史的一部分，并利用艺术促进社区创伤后的疗愈。例如，在1995年俄克拉荷马城爆炸事件后，美国国家艺术基金会主导了设计研讨会，以创建一个纪念碑，纪念在袭击中遇难的168名男女和儿童。在2005年卡特里娜、丽塔和威尔玛飓风之后，美国国家艺术基金会投资了70万美元，以支持墨西哥湾沿岸的情感和身体恢复。而在2017年，该机构向佛罗里达州和德克萨斯州的州艺术机构提供了紧急资金。向受到哈维和厄玛飓风影响的艺术家和组织重新拨款。国家遗产应急工作组还参与了帮助艺术机构为应对紧急情况做好准备和响应的联盟的指导委员会，包括全国艺术备灾与应急响应联盟（NCAPER）和国家遗产应急工作组（HENTF）。

NEA 拼接译文：

> 马蒂斯曾前往美属维尔京群岛和波多黎各，协助美国国家艺术基金会在毁灭性风暴后的救援工作。这是艺术基金会长期以来应对自然和人为灾害的历史的一部分，并利用艺术促进社区创伤后的康复。例如，在1995年俄克拉荷马城爆炸案后，美国国家艺术基金会主导了设计研讨会，以创建一个纪念碑，纪念在袭击中遇难的168名男女和儿童。在2005年哈维飓风、丽塔飓风和威尔玛飓风之后，艺术基金会投资了70万美元，以支持墨西哥湾沿岸的情感和身体恢复。而在2017年，该机构向佛罗里达州和德克萨斯州的州艺术机构提供了紧急资金，以重新拨款给受到哈维飓风和艾尔玛飓风影响的艺术家和组织。国家艺术基金会还参与了帮助艺术机构准备和应对紧急情况的联盟的指导委员会，包括全国艺术备灾与应急响应联盟（NCAPER）和国家遗产应急工作组（HENTF）。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 4 | 2 |
| fluency | 2 | 3 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 10 | 1 | -9 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### NEA_Arts-whole-en / chain-5b61c9f8fababd00f6d52830567454b6787821946ee810f6c961ce0f62e22c54 / page

Source refs: p10#5 → p11#4

原文：

> The mural’s creation is already underway, and depicts the Cataño that was—a beautiful area filled with mangroves. A girl, representing leads to generating the image is fundamental to the healing process. It is in this discussion that we m a k e s e n s e o f o u r experiences,” she said. “Healing is about not denying the situations we’re in and forgetting them, but turning them into stories of what we are able to do and what we can overcome.”

baseline 拼接译文：

> 壁画的创作已经开始，描绘了曾经的Cataño——一个充满红树林的美丽地区。一位女孩，代表着对于生成图像至关重要，属于疗愈过程的一部分。在这个讨论中，我们能够理解我们的经历，”她说。“疗愈并不是否认我们所处的情况或忘记它们，而是将它们转化为我们能够做的事情和我们能够克服的故事。”

NEA 拼接译文：

> 壁画的创作已经开始，描绘的是曾经的卡塔尼奥——一个被红树林环绕的美丽地区。一位女孩，代表着生成图像的过程，这对治愈过程至关重要。她说：“在这个讨论中，我们能够理解我们的经历。治愈并不是否认我们所处的情况和忘记它们，而是将它们转化为我们能够做的事情和我们能够克服的故事。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 2 | 0 |
| fluency | 2 | 3 | 1 |
| coherence | 3 | 3 | 0 |
| penalty | 5 | 10 | 5 |
| omission | 1 | 1 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-e9df4006e7543f7a50df338d87ac80b8a848e8c530b2ac37874e2dcaa800d71a / page

Source refs: p13#22 → p14#1

原文：

> Suzi Anderson, programs manager for Clackamas County Arts Alliance and an Ask the Question organizer, recalls the group’s first encounter with Jane. “At the beginning of the program, we had a meet-and-greet with the artists and participants, and she was so physically uncomfortable even being in the space with everyone,” Anderson said, noting that Jane suffered from intense anxiety and was unable to work.

baseline 拼接译文：

> 克拉克默斯县艺术联盟的项目经理苏茜·安德森（Suzi Anderson）和“问出那个问题”的组织者回忆起该小组与简（Jane）的第一次接触。“在项目开始时，我们与艺术家和参与者进行了见面会，她在与大家同处一室时感到非常不适，”安德森说，并指出简遭受严重的焦虑，无法工作。

NEA 拼接译文：

> 苏茜·安德森，克拉克默斯县艺术联盟的项目经理以及“问出那个问题”的组织者，回忆起该小组与简的第一次接触。“在项目开始时，我们与艺术家和参与者进行了见面会，她在与大家同处一室时感到非常不适，”安德森说，并指出简遭受着强烈的焦虑，无法工作。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 4 | 3 | -1 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 1 | 1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-0a2c12f301122f78d1b583a00ed1cd9d21ca6b5b480c4cdbe7cc71002f89c379 / page

Source refs: p14#4 → p15#2

原文：

> Anderson described how Jane was even the very first to respond when a local media partner requested participant volunteers for a television interview. “She said that she’d love to talk and did an amazing job,” said Anderson. “They filmed her positive,” said Anderson. “People have told us that it’s an amazing way to capture people’s stories, that it sends the message that we are all in this together. Those portraits look just like the rest of us. These survivors, these people, are our people, and talking about suicide is a conversation that we, as a community, can have.”

baseline 拼接译文：

> 安德森描述了简是如何在当地媒体合作伙伴请求参与者志愿者进行电视采访时，第一时间作出回应的。“她说她很乐意谈谈，并且表现得非常出色，”安德森说。“他们在她的肖像前拍摄了她，积极的，”安德森说。“人们告诉我们，这是一种捕捉人们故事的惊人方式，它传达了我们都是一体的这个信息。这些肖像看起来就像我们其他人。这些幸存者，这些人，都是我们的人，谈论自杀是我们作为一个社区可以进行的对话。”

NEA 拼接译文：

> 安德森描述了简是如何在当地媒体合作伙伴请求参与者志愿者进行电视采访时，第一时间作出回应的。“她说她很乐意谈谈，并且表现得非常出色，”安德森说。“他们拍摄了她积极的一面，”安德森说。“人们告诉我们，这是一种捕捉人们故事的绝妙方式，传达出我们都是一体的这个信息。这些肖像看起来就像我们其他人一样。这些幸存者，这些人，都是我们的人，谈论自杀是我们作为一个社区可以进行的对话。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 3 | 1 |
| fluency | 2 | 3 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 5 | 2 | -3 |
| omission | 0 | 1 | 1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### NEA_Arts-whole-en / chain-a47d7d2949be642bb824fa9a5a2ecb33d3115537a97cf38085ac8d2c088f7a2b / column

Source refs: p14#2 → p14#3

原文：

> Through the course of creating the Ask the Question exhibition however, organizers witnessed a remarkable evolution. “When we opened the exhibit in September, she was there with a lovely haircut, a beautiful neon pink dress, and she was glowing,” said Danielsen. “She told us that there was something so special to her about sharing her story, and feeling that her experience could help others in need. It gave her courage to believe that such a scary experience in her life—her attempt at suicide—could have a different purpose. The program helped her find a voice that she didn’t know existed.”

baseline 拼接译文：

> 然而，在创建“问出那个问题”展览的过程中，组织者见证了一个显著的演变。丹尼尔森说：“当我们在九月份开放展览时，她以一头漂亮的发型、华丽的霓虹粉色裙子出现，光彩照人。”她告诉我们，她分享自己的故事对她来说是如此特别，感觉她的经历能够帮助有需要的人。这让她有勇气相信，生活中如此可怕的经历——她的自杀尝试——可以有不同的意义。这个项目帮助她找到了一个她不知道存在的声音。”

NEA 拼接译文：

> 然而，在创建“问出那个问题”展览的过程中，组织者目睹了一种显著的演变。丹尼尔森说：“当我们在九月开幕时，她以一头漂亮的发型和一条美丽的霓虹粉色裙子出现在那里，光彩照人。”“她告诉我们，分享她的故事对她来说有着特别的意义，感觉她的经历能够帮助有需要的人。这让她有勇气相信，生活中这样一个可怕的经历——她的自杀尝试——可以有不同的目的。这个项目帮助她找到了一个她不知道自己拥有的声音。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 3 | 3 | 0 |
| coherence | 2 | 4 | 2 |
| penalty | 5 | 1 | -4 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### NEA_Arts-whole-en / chain-60c7c6b8065abaa82becb26ae3c287991d18b8f2a4cd2e7db29e6bb54559d13d / column

Source refs: p17#5 → p17#6

原文：

> Dr. Mark VandeBraak, a music therapist and thanatologist at Avera Behavioral Health Center who works with Music as Medicine, agreed, noting that the program “can brighten the mood,” as he described it. “It can add a different dimension of the day, something to look forward to, something to provide hope, and something to instill confidence.”

baseline 拼接译文：

> 马克·范德布拉克博士是阿维拉行为健康中心的音乐治疗师和死亡学家，他与“音乐即良药”合作。他同意这一观点，并指出该项目“可以改善情绪”，正如他所描述的那样。“它可以为一天增添不同的维度，提供期待的事物，带来希望，并增强信心。”

NEA 拼接译文：

> 马克·范德布拉克博士是阿维拉行为健康中心的音乐治疗师和死亡学家，他参与了“音乐即良药”项目，他同意这一观点，并指出该项目“可以提升情绪”，正如他所描述的那样。“它可以为一天增添不同的维度，带来期待，提供希望，并培养信心。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 3 | 4 | 1 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 0 | -1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-2bbdc953fbc4b766ffd1abe7d02ca401e8f9d13f69130429e764829cee423115 / column

Source refs: p17#3 → p17#4

原文：

> “Having the opportunity to help people through a difficult time is something that we really pride ourselves on,” said Kristy Kayser, the SDSO community engagement manager. Kayser said musicians frequently hear from healthcare staff about patients who haven’t left their room in weeks, but get up from their beds because they heard music and wanted to see the performance. For bed-bound hospice p a t i e n t s , e v e n j u s t hearing music drifting to their rooms from the lobby can provide a momentary escape from their circumstances. “It’s about making people feel like they are a part of something,” she said.

baseline 拼接译文：

> “能够在困难时期帮助人们是我们非常自豪的事情，”SDSO社区参与经理Kristy Kayser说道。Kayser表示音乐家们经常听到医疗工作人员提到一些患者已经好几周没有离开过房间，但因为听到了音乐而起床想要观看演出。对于卧床的临终关怀患者来说，甚至仅仅是听到从大堂飘来的音乐，也能让他们暂时逃离当前的境况。“这就是让人们感受到他们是某个事物的一部分，”她说。

NEA 拼接译文：

> “能够在困难时期帮助他人是我们非常自豪的事情，”南达科他交响乐团的社区参与经理克里斯蒂·凯瑟说道。凯瑟表示，音乐家们经常听到医疗工作人员提到一些患者已经好几周没有离开他们的房间，但因为听到了音乐而起床，想要观看表演。对于卧床不起的临终关怀患者来说，甚至仅仅是听到从大堂传来的音乐，也能让他们暂时逃离当前的境况。她说：“这就是让人们感到自己是某个事物的一部分。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 4 | 1 |
| fluency | 3 | 3 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 2 | 1 | -1 |
| omission | 1 | 0 | -1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-a2dfe7b1673ed9bb3308adfae222146bbbfe278e487bd4b708dc031bea48e6eb / page

Source refs: p20#8 → p21#2

原文：

> The current Shakespeare in the Streets project, built around As You Like It, tackles the urban and rural divide, which Ridgely believes is “one of, if not the most urgent issue facing the country today.” He further believes that arts organizations may have inadvertently exacerbated this tension between urban communities and rural ones. “It’s so easy for us as arts organizations to be so city- centric; that’s where the resources are,” he said. “It leaves out an enormous number of people who don’t have easy physical access to {v1}urban areas.{v2}”

baseline 拼接译文：

> 当前的“街头莎士比亚”项目围绕着<style id='1'>《皆大欢喜》</style>展开，旨在解决城市与乡村之间的分歧，Ridgely认为这是“当今国家面临的最紧迫问题之一，甚至可能是最紧迫的问题。”他进一步认为，艺术组织可能无意中加剧了城市社区与乡村社区之间的紧张关系。“作为艺术组织，我们很容易变得以城市为中心；资源都在那里，”他说。“这使得大量没有便捷物理通道的人被排除在外，{v1}城市地区。{v2}”

NEA 拼接译文：

> 当前的“街头莎士比亚”项目围绕《皆大欢喜》展开，探讨了城市与乡村之间的鸿沟，里杰利认为这是“当今国家面临的最紧迫问题之一，甚至可能是最紧迫的问题。”他进一步认为，艺术组织可能无意中加剧了城市社区与乡村社区之间的紧张关系。“作为艺术组织，我们很容易变得以城市为中心；资源都集中在那里，”他说。“这使得大量没有便捷物理通道的人被排除在外，无法接触到{v1}城市地区。{v2}”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 2 | 3 | 1 |
| fluency | 2 | 3 | 1 |
| coherence | 2 | 4 | 2 |
| penalty | 5 | 1 | -4 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 1 | 0 | -1 |

### NEA_Arts-whole-en / chain-11095848ce6be16ea04f7eb6805587030ebe593a05bdc3af55bd167cfbdda8b1 / column

Source refs: p20#4 → p20#5

原文：

> Each Shakespeare in the Streets project is built on a series of relationships. Once Shakespeare Festival St. Louis has identified the neighborhood in which the company wants to work, they build a relationship with a partnering organization in that location. For past projects, partners have included mayors’ offices, libraries, and a number of community nonprofits. Then, with the help of the project partner, a team of artists put together by Shakespeare Festival deploys to the chosen neighborhood over the course of 12 to 18 months, and fosters connections with community members through interviews, story circles, workshops, and other relationship-building activities.

baseline 拼接译文：

> 每个“街头莎士比亚”项目都是建立在一系列关系之上的。一旦圣路易斯莎士比亚戏剧节确定了公司希望开展工作的社区，他们便与该地区的合作组织建立关系。在过去的项目中，合作伙伴包括市长办公室、图书馆以及许多社区非营利组织。然后，在项目合作伙伴的帮助下，由圣路易斯莎士比亚戏剧节组建的艺术家团队将在12到18个月的时间内前往选定的社区，通过访谈、故事圈、工作坊和其他建立关系的活动与社区成员建立联系。

NEA 拼接译文：

> 每个“街头莎士比亚”项目都是建立在一系列关系之上的。一旦圣路易斯莎士比亚戏剧节确定了公司希望工作的社区，他们便会与该地区的合作组织建立关系。在过去的项目中，合作伙伴包括市长办公室、图书馆以及一些社区非营利组织。然后，在项目合作伙伴的帮助下，由圣路易斯莎士比亚戏剧节组建的一支艺术家团队将在12到18个月的时间内前往选定的社区，通过访谈、故事圈、工作坊和其他建立关系的活动与社区成员建立联系。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 4 | 4 | 0 |
| coherence | 4 | 4 | 0 |
| penalty | 0 | 0 | 0 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-03064cfdadb201d93a832312a1b969565ac95b576cd78b234f6078bc17ab5118 / page

Source refs: p21#7 → p22#1

原文：

> There are many stark differences between the two populations. For example, Normandy has for a long time been a predominantly African-American community, while Brussels is populated by the descendants of German settlers. Brussels has only one high school serving four communities, and the school’s enrollment hovers around 80 students. Normandy High School, on the other hand, serves 24 St. Louis communities, with an enrollment of nearly 500 students. While Normandy High has a dedicated drama teacher and a thriving fine arts department, Brussels High has no tradition of theater activities.

baseline 拼接译文：

> <style id='1'>这两个群体之间存在许多明显的差异。</style>例如，诺曼底长期以来一直是一个以非裔美国人为主的社区，而布鲁塞尔则是德国移民的后裔所居住。布鲁塞尔只有一所高中为四个社区服务，学校的注册人数徘徊在大约80名学生。另一方面，诺曼底高中服务于24个圣路易斯社区，注册人数接近500名学生。虽然诺曼底高中有一位专职戏剧老师和一个蓬勃发展的美术部门，但布鲁塞尔高中没有戏剧活动的传统。

NEA 拼接译文：

> 这两个社区之间存在许多明显的差异。例如，诺曼底长期以来一直是一个以非裔美国人为主的社区，而布鲁塞尔则是德国移民的后裔所居住的地方。布鲁塞尔只有一所高中，服务于四个社区，学校的注册人数大约在80名学生左右。另一方面，诺曼底高中服务于24个圣路易斯社区，注册人数接近500名学生。虽然诺曼底高中有一位专职戏剧老师和一个蓬勃发展的美术部门，但布鲁塞尔高中没有戏剧活动的传统。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 3 | 4 | 1 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 0 | -1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-eb1d23f68c9d8b04778b054b61c8c292f904037c22d504551c8e5c2ba7c4122a / column

Source refs: p22#3 → p22#4

原文：

> “What feels painful and what feels like a wound to any person is that feeling of invisibility, of not being seen, of not being understood,” said Ridgely. “The sense of isolation or alienation is as true in Brussels, Illinois, as it is in Normandy, St. Louis, {v1}which is something{v2}we would never know if we weren’t doing the work of going to those communities and getting to know those people.”

baseline 拼接译文：

> “对任何人来说，痛苦和伤口的感觉就是那种无形的感觉，没有被看见，没有被理解，”Ridgely说。“孤立或疏离的感觉在布鲁塞尔、伊利诺伊州和诺曼底、圣路易斯都是如此，{v1}这正是{v2}如果我们不去那些社区，了解那些人，我们永远不会知道的事情。”

NEA 拼接译文：

> 里杰利说：“对任何人来说，痛苦和伤口的感觉就是那种无形感、被忽视的感觉、以及不被理解的感觉。孤立或疏离的感觉在布鲁塞尔、伊利诺伊州和诺曼底、圣路易斯都是如此，{v1}这正是{v2}如果我们不去那些社区，了解那些人，我们永远不会知道的事情。”

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 3 | 0 |
| fluency | 2 | 2 | 0 |
| coherence | 4 | 3 | -1 |
| penalty | 2 | 7 | 5 |
| omission | 0 | 1 | 1 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |

### NEA_Arts-whole-en / chain-7bdc6c860676fc978e143641be404fc18259d0ff4c233a23f43bdc525cd31385 / page

Source refs: p22#5 → p23#1

原文：

> In this version of the project, Shakespeare Festival teaching artists are working with students in both locations on an opt-in, in-school basis. As it’s still early in the process, the students haven’t yet been introduced to As You Like It. They have, however, been engaging in guided activities and writing prompts that mirror the action of the play with questions such as, “Have you ever had a crush? Have you ever run away from something?”

baseline 拼接译文：

> 在这个项目的版本中，莎士比亚节的教学艺术家正在两个地点与学生进行自愿的校内合作。由于这一过程仍处于早期阶段，学生们尚未接触《皆大欢喜》。然而，他们已经参与了引导性的活动和写作提示，这些活动与剧本的情节相呼应，提出了诸如“你有没有过暗恋？你有没有逃避过什么？”这样的问题。

NEA 拼接译文：

> 在这个项目的版本中，莎士比亚节的教学艺术家正在两个地点与学生进行自愿的校内合作。由于这一过程仍处于早期阶段，学生们尚未接触《皆大欢喜》。然而，他们参与了与剧本情节相呼应的引导活动和写作提示，提出了诸如“你有没有过暗恋？你有没有逃避过什么？”这样的问题。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 3 | 2 | -1 |
| fluency | 3 | 4 | 1 |
| coherence | 4 | 3 | -1 |
| penalty | 1 | 6 | 5 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 1 | 1 |

### NEA_Arts-whole-en / chain-9756deab099cfad427514ec31b973c5f1b22acb62cb22723b61e80a284a848b5 / column

Source refs: p23#3 → p23#4

原文：

> Over the summer, the playwright will take on alchemizing the community stories with the text of As You Like It before passing it on to a production team and cast made up of both Shakespeare Festival staff and members of the Normandy and Brussels communities.

baseline 拼接译文：

> 在夏季，这位剧作家将把社区故事与《皆大欢喜》的文本结合起来，然后传递下去给一个由莎士比亚节工作人员和诺曼底及布鲁塞尔社区成员组成的制作团队和演员阵容。

NEA 拼接译文：

> 在夏季，这位剧作家将把社区故事与《皆大欢喜》的文本结合起来，然后交给一个由莎士比亚节的工作人员以及诺曼底和布鲁塞尔社区成员组成的制作团队和演员。

| metric | baseline | NEA | delta=NEA-baseline |
|---|---:|---:|---:|
| adequacy | 4 | 4 | 0 |
| fluency | 3 | 4 | 1 |
| coherence | 4 | 4 | 0 |
| penalty | 1 | 0 | -1 |
| omission | 0 | 0 | 0 |
| duplication | 0 | 0 | 0 |
| boundary_break | 0 | 0 | 0 |
