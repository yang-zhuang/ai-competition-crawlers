# 交通标识识别挑战赛

- 标识: traffic-signs
- 链接: https://challenge.xfyun.cn/topic/info?type=traffic-signs
- 状态: 进行中
- 类别: AI算法赛
- 行业: 计算机视觉
- 奖金: 1
- 队伍数: 496
- 主办方: 科大讯飞股份有限公司、信阳学院、广东理工学院

## 赛题详情

**本赛道获奖名单已公示：**

**一等奖（1支队伍）：LOYqFSxE9**

**二等奖（2支队伍）：5jjYkR1CV、vOQu1v2y0**

**三等奖（5支队伍）：一定队、OcnXtuA4r、侥幸而已、MGzSv1duY、ZA20v7Na1**

**优秀奖（5支队伍）：机器都还在学习、Challenge+、Seekers、nUjCltA2l、熊猫烧香**

# 一、赛事背景

随着自动驾驶和智能辅助驾驶技术的快速发展，道路交通安全和效率受到了前所未有的关注。交通标识在自动驾驶和智能辅助驾驶系统中扮演着至关重要的角色，它们为车辆提供了关键的信息和指引。然而，由于路况复杂、标识种类繁多，传统的交通标识识别方法面临着挑战，可能影响到车辆的行驶安全和效率。因此，利用最新的人工智能技术，开发出能够快速、准确地识别各类交通标识的算法模型成了亟待解决的问题。

# 二、赛事任务

本次比赛旨在通过人工智能技术实现对交通标识图片的自动识别与分类。比赛的参赛者需要基于提供的交通标识图片数据集，设计和训练一个能够高效、准确地识别和分类不同交通标识的人工智能模型。比赛的评判标准为模型的准确率、召回率、精确率等指标。通过本次比赛，我们期待能够开发出一种高效、准确的算法，以提高自动驾驶车辆对道路环境的感知能力，从而实现更安全、更高效的智能交通系统的构建。

# 三、评审规则

## 1.数据说明

所提供的数据大约包含62个标志类别和9000+对应的交通标识图片，图像分为训练数据集和测试数据集两个子数据集。训练数据集包含9808幅图像，测试集A包含968幅图像。本赛题测试集B将于8月15日发布。

其中交通标识名称对应的label如下表：

|Sign Name|label|Sign Name|label|
|----|----|----|----|
|Speed limit (5km)|	0|ZigZag Curve|31|
|Speed limit (15km)|	1	|Bicycles crossing|	32|
|Speed limit (20km)|	2	|Keep Right|	33|
|Speed limit (30km)|	3	|Keep Left|	34|
|Speed limit (40km)|	4	|Roundabout mandatory|	35|
|Speed limit (50km)|	5	|Watch out for cars|	36|
|Speed limit (60km)|	6	|Slow down and give way|	37|
|Speed limit (70km)|	7	|Continuous detours|	38|
|speed limit (80km)|	8	|Slow walking|	39|
|speed limit (100km)|	9	|Horn|	40|
|speed limit (120km)|	10	|Uphill steep slope|	41|
|End of speed limit|	11	|Downhill steep slope|	42|
|End of speed limit (50km)|	12	|Under Construction|	43|
|End of speed limit (80km)|	13	|Heavy Vehicle Accidents|	44|
|Dont overtake from Left|	14	|Parking inspection|	45|
|No stopping|	15	|Stop at intersection|	46|
|No Uturn|	16	|Train Crossing|	47|
|No Car|	17	|Fences|	48|
|No horn|	18	|Dangerous curve to the right|	49|
|No entry	|19	|Go Right|	50|
|No passage|	20	|Go Left or right|	51|
|Dont Go Right|	21	|Dangerous curve to the left|	52|
|Dont Go Left or Right|	22	|Go Left|	53|
|Dont Go Left|	23	|Go straight|	54|
|Dont Go straight|	24	|Go straight or right|	55|
|Dont Go straight or Right|	25	|Children crossing|	56|
|Dont Go straight or left|	26	|Care bicycles crossing|	57|
|Go right or straight|	27	|Danger Ahead|	58|
|Go left or straight|	28	|Traffic signals|	59|
|Village|	29	|Zebra Crossing|	60|
|Uturn|	30	|Road Divider|	61|

## 2.评估指标

本模型依据提交的结果文件，采用macro-F1 score进行评价。

## 3.评测及排行

(1)本赛题均提供下载数据，选手根据要求提交作品。

(2)排行按照得分从高到低排序，排行榜将选择队伍的历史最优成绩进行排名。

# 四、作品提交要求

1、文件格式：按照csv格式提交

2、文件大小：无要求

3、提交次数限制：每支队伍每天最多3次

4、文件详细说明：

(1)以csv格式提交，编码为UTF-8，第一行为表头；

(2) 提交格式见样例。

|ImageID|	label|
|----|----|
|0ee1144f-4d3f-4278-8afc-6b42bb9f0872.png|	6|
|4b4fcbb7-1e78-44e3-a1c6-a2fef12cd815.png|	23|
|7eb01e4a-6b79-4389-9d7e-6cc9ad752035.png|	8|
|3f199633-f42b-4f70-9af3-35c38ea9db02.png|	12|
|6b937ec6-81c5-43c0-ba13-835a2ce91169.png|	19|
|38fc8a2d-e859-4cf0-b0c0-dbd0a8496518.png|	7|
|1a309943-0d09-41ba-ac75-7f295187a3cd.png|	33|
|07d9917b-c80f-451c-950b-d9cb2cc495f6.png|	2|
|2d11656c-7782-4051-bc7e-5524f4a1c69a.png|	61|
|26faf0b4-e7e5-4246-ae79-38347e084b99.png|	41|
|...	| |
5、前13支队伍需要上传以下文件：

（1）模型源代码，提交规范参看[《科大讯飞-代码审核规范》](https://ai-contest-static.xfyun.cn/2021/%E7%A7%91%E5%A4%A7%E8%AE%AF%E9%A3%9E-%E4%BB%A3%E7%A0%81%E5%AE%A1%E6%A0%B8%E8%A7%84%E8%8C%83.pdf)；

（2）模型说明PPT。
注：以上文件提交作为最终评定奖项排名和奖金发放的依据，对于未提交、复现未成功或审核不通过的队伍，将取消资格和比赛奖励。

# 五、赛程规则

## 1、本赛题实行一轮赛制

## 2、赛程周期（6月9日- 8月17日）

（1）A榜阶段（6月9日10:00 - 8月14日17:00）

6月9日10：00：发布训练集、测试A榜数据(测试集A)（即开启比赛榜单）


（2）B榜阶段（8月15日00:00 - 8月17日17:00）

8月15日00：00：测试B榜数据(测试集B)发布

8月17日17：00：测试B榜最终测试结果提交截止

（3）公布名次（8月24日10:00）

注意：

1）参赛队伍可在测试A榜截止之前，随时上传测试集A榜的计算结果，平台会及时更新各队伍的最新排名情况。测试集A榜不计入比赛最终成绩（即B榜成绩）。

2）最终比赛结果将依据B榜测试集的成绩决定。

3）评测B榜阶段提交规范和A榜阶段保持一致。

# 六、奖项设置

本赛题设立一、二、三等奖及优秀奖5名，具体详情如下：（总共10000元）

一等奖：1支队伍，一等奖证书，奖金：2000元；

二等奖：2支队伍，二等奖证书，奖金：1500元；

三等奖：5支队伍，三等奖证书，奖金：1000元；

优秀奖：5支队伍，优秀选手证书；

所有证书将由本赛题联合举办方共同颁发。

## 常见问题

1．数据使用有哪些要求？

本次大赛提供的全部数据、信息等，视为科大讯飞的保密信息。未经允许，任何人不可以任何形式使用、传播、披露、授权他人使用。

2、限制原则是什么？

作品必须健康、合法、无任何不良信息及商业宣传行为，不违反任何中华人民共和国有关法律。须保证原创性，不侵犯任何第三方知识产权或其他权利；一经发现或经权利人指出，主办方将直接取消其参赛资格，科大讯飞保留赛事解释权。

3、 是否可以使用外源训练集（公开的数据集或者非公开的数据集）？

不可以使用外源训练集。

4、是否可以利用赛题规则之外的方式参与比赛（作弊行为界定及处罚）？

任何使用赛题规则范围之外的漏洞进行刷分等行为视为作弊，赛事组委会有权取消该选手成绩。尤其是同一团队组建多支队伍提交多次结果的刷榜的行为，一经发现则取消所有雷同队伍的成绩。赛事组委会保留最终解释权。

5、可以将数据集用于科研、论文吗？

可以。

6、是否可以使用预训练模型？

可以使用开源经典预训练模型，但前13名的参赛选手需要准备完整的项目代码和算法说明文档，包含所使用的开源框架和预训练模型等。
