# 基于论文摘要的文本分类与关键词抽取挑战赛

- 标识: abstract-of-the-paper
- 链接: https://challenge.xfyun.cn/topic/info?type=abstract-of-the-paper
- 状态: 进行中
- 类别: AI算法赛
- 行业: 自然语言处理
- 奖金: 1
- 队伍数: 2682
- 主办方: 沈阳药科大学

## 赛题详情

# 请本赛题排行榜前3位的队伍通过作品说明提交源代码、模型以及说明文档，截止时间为07/29 23:59:59，若文件过大可发送至官网邮箱：AICompetition@iflytek.com，若截止时间内未提交，官方会通过电话联系相关选手，若未接通和接通后3日内未提交，则视为弃权。具体提交规范请点击下载：[科大讯飞-代码审核规范](https://ai-contest-static.xfyun.cn/2021/%E7%A7%91%E5%A4%A7%E8%AE%AF%E9%A3%9E-%E4%BB%A3%E7%A0%81%E5%AE%A1%E6%A0%B8%E8%A7%84%E8%8C%83.pdf)

# 一、赛事背景

医学领域的文献库中蕴含了丰富的疾病诊断和治疗信息，如何高效地从海量文献中提取关键信息，进行疾病诊断和治疗推荐，对于临床医生和研究人员具有重要意义。

# 二、赛事任务

本任务分为两个子任务：

1. 机器通过对论文摘要等信息的理解，判断该论文是否属于医学领域的文献。

2. 提取出该论文关键词。

## 任务1示例：

输入：

论文信息，格式如下：

   Inflammatory Breast Cancer: What to Know About This Unique, Aggressive Breast Cancer.，

  \[Arjun Menta, Tamer M Fouad, Anthony Lucci, Huong Le-Petross, Michael C Stauder, Wendy A Woodward, Naoto T Ueno, Bora Lim]，

  Inflammatory breast cancer (IBC) is a rare form of breast cancer that accounts for only 2% to 4% of all breast cancer cases. Despite its low incidence, IBC contributes to 7% to 10% of breast cancer caused mortality. Despite ongoing international efforts to formulate better diagnosis, treatment, and research, the survival of patients with IBC has not been significantly improved, and there are no therapeutic agents that specifically target IBC to date. The authors present a comprehensive overview that aims to assess the present and new management strategies of IBC.，

  Breast changes; Clinical trials; Inflammatory breast cancer; Trimodality care.

输出：

是

## 任务2示例：

输入：

  Inflammatory Breast Cancer: What to Know About This Unique, Aggressive Breast Cancer.，

  \[Arjun Menta, Tamer M Fouad, Anthony Lucci, Huong Le-Petross, Michael C Stauder, Wendy A Woodward, Naoto T Ueno, Bora Lim]，

  Inflammatory breast cancer (IBC) is a rare form of breast cancer that accounts for only 2% to 4% of all breast cancer cases. Despite its low incidence, IBC contributes to 7% to 10% of breast cancer caused mortality. Despite ongoing international efforts to formulate better diagnosis, treatment, and research, the survival of patients with IBC has not been significantly improved, and there are no therapeutic agents that specifically target IBC to date. The authors present a comprehensive overview that aims to assess the present and new management strategies of IBC.

输出：

\[Breast changes,Clinical trials, Inflammatory breast cancer,Trimodality care]

# 三、评审规则

## 1.数据说明

训练集与测试集数据为CSV格式文件，各字段分别是标题、作者、摘要、关键词。

## 2.评估指标

任务一采用F1score进行评价：

![](https://ai-contest-static.xfyun.cn/dashboard/2023-04-21/23e4c912-c4e8-444d-9385-e0a2c94768c4/20.png)

任务二采用文献关键词抽取准确率进行评价：

![](https://ai-contest-static.xfyun.cn/dashboard/2023-04-21/2dde8d09-93a3-439b-b411-686b9c93e668/21.png)

其中N为文献总数。

最终评估指标为：任务一得分\*40%+任务二得分\*60%

## 3.评测及排行

1、本赛题均提供下载数据，选手在本地进行算法调试，在比赛页面提交结果。

2、每支团队每天最多提交3次。

3、排行按照得分从高到低排序，排行榜将选择团队的历史最优成绩进行排名。

# 四、作品提交要求

提交csv格式文件，编码格式为UTF-8，第一行为表头。包含三个字段，分别是标题、论文关键词、论文类别。抽取的论文关键词数量不超过40。具体格式见提交示例文件。

# 五、赛程规则

## 6月9日-7月26日

1、6月9日10：00发布训练集、开发集、测试集（即开启比赛榜单）

2、7月24日00：00开放测试集B对选手提交算法进行评测，开放时间为两天，7月26日17：00截止提交。最终以测试集B最优成绩确定队伍成绩。

2、比赛作品提交截止日期为7月26日17：00，公布名次日期为7月27日10：00

## 现场答辩

1、最终前三名团队将受邀参加科大讯飞全球1024开发者节并于现场进行答辩

2、答辩以（10mins陈述+5mins问答）的形式进行

3、根据作品成绩和答辩成绩综合评分（作品成绩占比70％，现场答辩分数占比30％）

# 六、奖项设置

- 入围决赛

  - 科大讯飞1024开发者节全场通票

  - 决赛入围证书

  - 科大讯飞创孵基地绿色入驻通道

  - A.I.服务市场入驻特权

- 决赛胜出

  - 决赛奖金，赛道TOP3选手将阶梯获得赛道奖金，第一名5000元、第二名3000元、第三名2000元

  - 参与1024全球开发者节颁奖盛典，现场授予奖金、证书与定制奖杯

  - A.I.全链创业扶持

  - 绿色就业通道&实习就业Offer

## 常见问题

1、数据使用有哪些要求？

本次大赛提供的全部数据、信息等，视为科大讯飞的保密信息。未经允许，任何人不可以任何形式使用、传播、披露、授权他人使用。

2、限制原则是什么？

作品必须健康、合法、无任何不良信息及商业宣传行为，不违反任何中华人民共和国有关法律。须保证原创性，不侵犯任何第三方知识产权或其他权利；一经发现或经权利人指出，主办方将直接取消其参赛资格，科大讯飞保留赛事解释权。

3、作弊行为界定及处罚。

一旦发现任何利用平台或规则漏洞进行作弊的行为，以及其他一切使用不良手段影响竞赛公平、公正的行为，赛事组委会有权取消该选手成绩。尤其是同一团队组建多支队伍提交多次结果的刷榜行为，一经发现则取消所有雷同队伍的成绩。赛事组委会保留最终解释权。

4、比赛过程中可以使用除提供的数据外的其它数据吗？

不可以

5、可以使用预训练模型吗？

可以

6、可以将数据集用于科研、论文吗？

不可以

7、B榜数据集出了之后，A榜的测试集可以用来训练吗？

不可以
