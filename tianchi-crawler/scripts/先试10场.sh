# 用途: 先抓 10 场试试水，确认接口和导出都正常，再决定要不要抓全部
# 用法: sh scripts/先试10场.sh
# 参数:
#   --mode all       先抓列表，再抓每场详情
#   --max-items 10   只抓前 10 场
#   --delay 0.5      每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/tianchi-crawler && python main.py --mode all --max-items 10 --delay 0.5
