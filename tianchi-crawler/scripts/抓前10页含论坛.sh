# 用途: 抓前 10 页（约 100 场）的赛事正文 + 论坛帖子正文，公开接口无需登录，支持中断续跑
# 用法: sh scripts/抓前10页含论坛.sh
# 参数:
#   --mode all           先抓列表，再抓每场详情
#   --max-pages 10       只抓前 10 页列表，每页约 10 场
#   --with-forum         同时抓论坛帖子正文
#   --max-forum-pages 1  每场论坛只翻第 1 页（12条帖子），防止热门比赛帖子上千条拖慢整体
#   --delay 0.5          每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/tianchi-crawler && python main.py --mode all --max-pages 10 --with-forum --max-forum-pages 1 --delay 0.5
