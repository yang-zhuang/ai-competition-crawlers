# 用途: 抓取列表前 10 页（约 100 场）及每场赛题正文，支持中断后重跑、自动跳过已抓的场、按编号去重
# 用法: sh scripts/抓取前10页.sh
# 参数:
#   --mode all       先抓列表，再抓每场详情
#   --max-pages 10   只抓前 10 页列表，每页约 10 场
#   --delay 0.5      每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/tianchi-crawler && python main.py --mode all --max-pages 10 --delay 0.5
