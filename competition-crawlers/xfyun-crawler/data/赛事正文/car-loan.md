# 车辆贷款违约预测挑战赛

- 标识: car-loan
- 链接: https://challenge.xfyun.cn/topic/info?type=car-loan
- 状态: 进行中
- 类别: AI算法赛
- 行业: 数据挖掘
- 奖金: 0.23
- 队伍数: 883
- 主办方: 科大讯飞xDatawhale

## 赛题详情

## 请本赛题排行榜前10位的队伍通过作品说明提交源代码、模型以及说明文档，截止时间为2021/08/24 23:59:59，若文件过大可发送至官网邮箱：AICompetition@iflytek.com，若截止时间内未提交，官方会通过电话联系相关选手，若未接通和接通后5日内未提交，则视为弃权。具体提交规范请点击下载：[科大讯飞-代码审核规范](https://ai-contest-static.xfyun.cn/2021/%E7%A7%91%E5%A4%A7%E8%AE%AF%E9%A3%9E-%E4%BB%A3%E7%A0%81%E5%AE%A1%E6%A0%B8%E8%A7%84%E8%8C%83.pdf)

### 一、赛事背景

随着监管政策步入关键落地期，受合规监管标的限额影响，曾备受追捧的大额标的逐渐消失，小额分散的车贷业务成为网贷平台转型的主要方向之一。车贷资产由于进入门槛低、借款额度低、流动性高、限期短等优点，但做好风险防控依然是行业的主要问题之一。

国内某贷款机构就面临了这样的难题，该机构的借款人往往拖欠还款或拒不还款，导致该机构的不良贷款率居高不下。面对如此头疼的问题，该机构将部分贷款数据开放，诚邀大家帮助他们建立风险识别模型来预测可能违约的借款人（敏感信息已脱敏）。

### 二、赛事任务

给定某机构实际业务中的相关借款人信息，包含53个与客户相关的字段，其中loan_default字段表明借款人是否会拖欠付款。任务目标是通过训练集训练模型，来预测测试集中loan_default字段的具体值，即借款人是否会拖欠付款，以此为依据，降低贷款风险。

### 三、评审规则

#### 1. 数据说明

赛题数据由训练集和测试集组成，总数据量超过25w，包含52个特征字段。为了保证比赛的公平性，将会从中抽取15万条作为训练集，3万条作为测试集，同时会对部分字段信息进行脱敏。

|特征字段|字段描述|
|--|--|
|customer_id|客户标识符|
|main_account_loan_no|主账户申请贷款数量|
|main_account_active_loan_no|主账户申请的有效贷款数量|
|main_account_overdue_no|主账号逾期数量|
|main_account_outstanding_loan|主账户未偿还的贷款余额|
|main_account_sanction_loan|主账户所有贷款被批准的贷款金额|
|main_account_disbursed_loan|主账户所有贷款已发放的贷款金额|
|sub_account_loan_no|二级账户申请贷款数量|
|sub_account_active_loan_no|二级账户申请的有效贷款数量|
|sub_account_overdue_no|二级账户逾期数量|
|sub_account_outstanding_loan|二级账户未偿还的贷款金额|
|sub_account_sanction_loan|二级账户所有贷款被批准的贷款金额|
|sub_account_disbursed_loan|二级账户所有贷款已发放的贷款金额|
|disbursed_amount|已发放贷款金额|
|asset_cost|资产成本|
|branch_id|发放贷款的分行|
|supplier_id|发放贷款的车辆经销商|
|manufacturer_id|汽车制造商|
|year_of_birth|客户出生日期|
|disbursed_date|贷款日期|
|area_id|付款区域|
|employee_code_id|记录付款的对接员工|
|mobileno_flag|是否填写手机号|
|idcard_flag|是否填写身份证|
|Driving_flag|是否出具驾驶证|
|passport_flag|是否填写护照|
|credit_score|信用评分|
|main_account_monthly_payment|主账户月供金额|
|sub_account_monthly_payment|二级账户的月供金额|
|last_six_month_new_loan_no|过去六个月客户的新贷款申请数量|
|last_six_month_defaulted_no|过去六个月客户的违约数量|
|average_age|平均贷款期限|
|credit_history|信用记录|
|enquirie_no|客户查询贷款次数|
|loan_to_asset_ratio|贷款与资产比例|
|total_account_loan_no|所有账户申请贷款数量|
|main_account_inactive_loan_no|主账户申请的无效贷款数量|
|sub_account_inactive_loan_no|二级账户申请的无效贷款数量|
|total_inactive_loan_no|所有账户申请的无效贷款数量|
|total_overdue_no|所有账户的逾期次数
|total_outstanding_loan|所有账户的未结余额的总额|
|total_sanction_loan|来自所有账户的所有贷款被批准的贷款金额|
|total_disbursed_loan|为所有账户的所有贷款支付的贷款金额|
|total_monthly_payment|所有账户的月供金额|
|outstanding_disburse_ratio|已发放贷款总额/未偿还贷款总额（两者比例）|
|main_account_tenure|主账户还款期数|
|sub_account_tenure|二级账户还款期数|
|disburse_to_sactioned_ratio|已发放贷款/批准贷款（两者比例）|
|active_to_inactive_act_ratio|有效贷款次数/无效贷款次数（两者比例）|
|Credit_level|信用评分|
|employment_type|工作类型|
|age|年龄|
|loan_default|1表示客户逾期，0表示客户未逾期|

#### 2. 评估指标

本次竞赛的评价标准采用F1 score 指标，正样本为1。计算方法参考https://en.wikipedia.org/wiki/F1_score， 评估代码参考：

    from sklearn.metrics import f1_score
    y_pred = [0, 1, 1, 1, 0, 1]
    y_true = [0, 1, 0, 1, 1, 1] 

    score = f1_score(y_true, y_pred, average='macro')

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

    customer_id,loan_default
    14342,0
    94753,0
    140283,0

## 常见问题

1、训练模型过程中可以使用除提供的数据外的其它数据吗？

不可以。

2、可以使用预训练模型吗？

可以。但前十名的参赛选手需要准备完整的项目代码和算法说明文档，包含所使用的开源框架和预训练模型等。

3、作弊行为界定及处罚。

一旦发现任何利用平台或规则漏洞进行作弊的行为，以及其他一切使用不良手段影响竞赛公平、公正的行为，赛事组委会有权取消该选手成绩。赛事组委会保留最终解释权。
