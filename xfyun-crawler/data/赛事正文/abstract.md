# 基于论文摘要的文本分类与查询性问答

- 标识: abstract
- 链接: https://challenge.xfyun.cn/topic/info?type=abstract
- 状态: 进行中
- 类别: AI算法赛
- 行业: 自然语言处理
- 奖金: 1
- 队伍数: 1434
- 主办方: 沈阳药科大学

## 赛题详情

# 一、赛事背景

在人工智能领域的学习中，研读有关文献是非常重要的学习途径，而如何在汗牛充栋的论文库中，高效快速的检索到相关重要文献，就成为知识学习首先要解决的难点。

# 二、赛事任务

机器通过对论文摘要等信息的理解，划分论文类别。

输入：

论文信息，格式如下：

Sensors (Basel). 2022 May 20;22(10):3899. doi: 10.3390/s22103899.

Smart Sensorization Using Propositional Dynamic Logic.

Merino S(1), Burrieza A(2), Guzman F(3), Martinez J(1).

Author information:

(1)Department of Applied Mathematics, University of Malaga, 29071 Malaga, Spain.

(2)Department of Philosophy, University of Malaga, 29071 Malaga, Spain.

(3)Department of Electrical Engineering, University of Malaga, 29071 Malaga, Spain.

The current high energy prices pose a serious challenge, especially in the domestic economy. In this respect, one of the main problems is obtaining domestic hot water. For this reason, this article develops a heating system applied to a conventional water tank in such a way as to minimize the necessary energy supply by converting it, under certain circumstances, into atmospheric. For this purpose, the domotic system has been equipped with sensors that automate the pressurization of the compartment and solenoid valves that regulate the external water supply. This design, to which different level sensors are applied, sends the information in real time to an artificial intelligence system, by means of deductive control, which recognizes the states of the system. This work shows the introduction of an extension of propositional dynamic logic in the field of energy efficiency. Thanks to this formalism, a qualitative control of the program variables is achieved by incorporating qualitative reasoning tools. On the otherhand, it solves preventive maintenance systems through the early detection of faults in the installation. This research has led to the patenting of an intelligent domestic hot water system that considerably reduces energy consumption by setting disjointed heating intervals that, powered by renewable or non-renewable sources, are controlled by a propositional dynamic logic.

DOI: 10.3390/s22103899

PMID: 35632307

输出：

	电气

# 三、评审规则

## 1.数据说明

训练集与测试集数据为CSV格式文件，各字段分别是标题、作者、引用、摘要、DOI、Topic(Label)

## 2.评估指标

采用准确率Accuracy进行评价：

Accuracy=分类正确的文献数/总的文献数

## 3.评测及排行

1、本赛题均提供下载数据，选手在本地进行算法调试，在比赛页面提交结果。

2、每支团队每天最多提交3次。

3、排行按照得分从高到低排序，排行榜将选择团队的历史最优成绩进行排名。

# 四、作品提交要求

1、任务一提交csv格式文件，编码格式为UTF-8，第一行为表头。具体格式见提交示例。

2、排行榜更新结束后，前三名团队需提交代码和模型，具体提交规范请点击下载：[科大讯飞-代码审核规范](https://ai-contest-static.xfyun.cn/2021/%E7%A7%91%E5%A4%A7%E8%AE%AF%E9%A3%9E-%E4%BB%A3%E7%A0%81%E5%AE%A1%E6%A0%B8%E8%A7%84%E8%8C%83.pdf)

## 常见问题

1、 数据使用有哪些要求？

本次大赛提供的全部数据、信息等，视为科大讯飞的保密信息。未经允许，任何人不可以任何形式使用、传播、披露、授权他人使用。禁止手动标注测试集（允许除手动标注之外其他的利用方式），禁止手动修改训练集标签和测试集伪标签，一经发现则取消成绩。

2、 是否可以使用外源训练集（公开的数据集或者非公开的数据集）？

不允许使用外源非公开数据集（包括往期比赛的数据集），因其有损比赛公平公正且无法保证结果的可复现性。此外在预训练模型方面，可以使用已开源的预训练模型，但需要在决赛方案介绍中详细列出开源模型地址(github或其它托管平台)；不允许使用外源非公开数据集训练出来的模型作为预训练模型，因其有损比赛公平公正且无法保证结果的可复现性。

3、是否可以利用赛题规则之外的方式参与比赛？

任何使用赛题规则范围之外的漏洞进行刷分等行为视为作弊，赛事组委会有权取消该选手成绩。尤其是同一团队组建多支队伍提交多次结果的刷榜的行为，一经发现则取消所有雷同队伍的成绩。赛事组委会保留最终解释权。
