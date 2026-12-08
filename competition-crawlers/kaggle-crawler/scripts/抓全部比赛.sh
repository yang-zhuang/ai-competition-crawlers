# 用途: 抓 Kaggle 默认列表（约21场进行中的比赛）+ 赛题简介正文，需 token，支持中断续跑
# 用法: sh scripts/抓全部比赛.sh
# 参数:
#   --mode all      先抓列表，再抓每场详情
#   --delay 0.5     每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/kaggle-crawler && python main.py --mode all --delay 0.5
