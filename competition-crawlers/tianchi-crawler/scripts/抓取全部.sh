# 用途: 抓取天池大赛全部竞赛的列表 + 每一场的赛题说明和赛制正文（约 600 场，耗时较长，支持中断续跑）
# 用法: sh scripts/抓取全部.sh
# 参数:
#   --mode all       先抓列表，再抓每场详情
#   --delay 0.5      每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/tianchi-crawler && python main.py --mode all --delay 0.5
