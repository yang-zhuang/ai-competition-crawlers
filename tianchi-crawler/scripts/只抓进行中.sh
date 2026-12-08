# 用途: 只抓取当前正在报名的竞赛（实测约 13 场），适合定期查看新比赛
# 用法: sh scripts/只抓进行中.sh
# 参数:
#   --mode all       先抓列表，再抓每场详情
#   --active 1       只抓进行中的比赛，0 表示已结束，留空表示全部
#   --delay 0.5      每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/tianchi-crawler && python main.py --mode all --active 1 --delay 0.5
