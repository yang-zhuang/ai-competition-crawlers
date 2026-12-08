# 学术论文分类挑战赛

- 标识: academic-paper-classification
- 链接: https://challenge.xfyun.cn/topic/info?type=academic-paper-classification
- 状态: 进行中
- 类别: AI算法赛
- 行业: 自然语言处理
- 奖金: 0.23
- 队伍数: 473
- 主办方: 科大讯飞xDatawhale

## 赛题详情

## 请本赛题排行榜前10位的队伍通过作品说明提交源代码、模型以及说明文档，截止时间为09/14 23:59:59，若文件过大可发送至官网邮箱：AICompetition@iflytek.com，若截止时间内未提交，官方会通过电话联系相关选手，若未接通和接通后5日内未提交，则视为弃权。具体提交规范请点击下载：[科大讯飞-代码审核规范](https://ai-contest-static.xfyun.cn/2021/%E7%A7%91%E5%A4%A7%E8%AE%AF%E9%A3%9E-%E4%BB%A3%E7%A0%81%E5%AE%A1%E6%A0%B8%E8%A7%84%E8%8C%83.pdf)

### 一、赛事背景

随着人工智能技术不断发展，每周都有非常多的论文公开发布。现如今对论文进行分类逐渐成为非常现实的问题，这也是研究人员和研究机构每天都面临的问题。现在希望选手能构建一个论文分类模型。

### 二、赛事任务

本次赛题希望参赛选手利用论文信息：论文id、标题、摘要，划分论文具体类别。

赛题样例（使用\t分隔）：

* **paperid**：9821

* **title**：Calculation of prompt diphoton production cross sections at Tevatron and LHC energies

* **abstract**：A fully differential calculation in perturbative quantum chromodynamics is presented for the production of massive photon pairs at hadron colliders. All next-to-leading order perturbative contributions from quark-antiquark, gluon-(anti)quark, and gluon-gluon subprocesses are included, as well as all-orders resummation of initial-state gluon radiation valid at next-to-next-to-leading logarithmic accuracy.

* **categories**：hep-ph

### 三、评审规则

#### 1. 数据说明

训练数据和测试集以csv文件给出，其中：

* 训练集5W篇论文。其中每篇论文都包含论文id、标题、摘要和类别四个字段。

* 测试集1W篇论文。其中每篇论文都包含论文id、标题、摘要，不包含论文类别字段。

#### 2. 评估指标

本次竞赛的评价标准采用准确率指标，最高分为1。计算方法参考https://scikit-learn.org/stable/modules/generated/sklearn.metrics.accuracy_score.html， 评估代码参考：

    from sklearn.metrics import accuracy_score
    y_pred = [0, 2, 1, 3]
    y_true = [0, 1, 2, 3]
    accuracy_score(y_true, y_pred)

#### 3. 评测及排行

1、赛事提供下载数据，选手在本地进行算法调试，在比赛页面提交结果。

2、每支团队每天最多提交3次。

3、排行按照得分从高到低排序，排行榜将选择团队的历史最优成绩进行排名。

### 四、作品提交要求

文件格式：预测结果文件按照csv格式提交

文件大小：无要求

提交次数限制：每支队伍每天最多3次

预测结果文件详细说明：

1) 以csv格式提交，编码为UTF-8，第一行为表头；

2) 提交前请确保预测结果的格式与sample_submit.csv中的格式一致。具体格式如下：

paperid,categories

test_00000,cs.CV

test_00001,cs.DC

test_00002,cs.AI

test_00003,cs.NI

test_00004,cs.SE

### 五、赛程规则

正式赛
 
7月12日——8月11日

* 初赛截止成绩以团队在初赛时间段内最优成绩为准（不含测试排名）。

* 初赛作品提交截止日期为8月11日17:00；正式赛名次公布日期为8月12日10:00。

长期赛 

8月12日——10月24日

因赛事以学习实践为主，正式赛将转变为长期赛，供开发者学习实践。本阶段提交后，系统会根据成绩持续更新榜单，但该阶段榜单不再进行公示和奖励。

### 六、奖项设置

本赛题设立一、二、三等奖各一名，具体详情如下：

* 一等奖：1支队伍，周赛一等奖证书，奖金：1000元

* 二等奖：1支队伍，周赛二等奖证书，奖金：800元

* 三等奖：1支队伍，周赛三等奖证书，奖金：500元

## 常见问题

1、训练模型过程中可以使用除提供的数据外的其它数据吗？

不可以。

2、可以使用预训练模型吗？

可以。但前十名的参赛选手需要准备完整的项目代码和算法说明文档，包含所使用的开源框架和预训练模型等。

3、作弊行为界定及处罚。

一旦发现任何利用平台或规则漏洞进行作弊的行为，以及其他一切使用不良手段影响竞赛公平、公正的行为，赛事组委会有权取消该选手成绩。赛事组委会保留最终解释权。
