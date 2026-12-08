# 用途: 只抓 Kaggle 竞赛清单（名称/类别/奖金/队伍数/截止时间/链接），不抓详情，最快
# 用法: sh scripts/抓列表.sh
# 参数:
#   --mode list   只抓列表
#   --delay 0.5   每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/kaggle-crawler && python main.py --mode list --delay 0.5
