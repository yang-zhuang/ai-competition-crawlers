# 用途: 抓取天池大赛全部竞赛的列表信息（名称、奖金、队伍数、时间、标签），不抓赛题正文，最快
# 用法: sh scripts/抓取列表.sh
# 参数:
#   --mode list      只抓列表，不抓赛题详情
#   --delay 0.5      每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/tianchi-crawler && python main.py --mode list --delay 0.5
