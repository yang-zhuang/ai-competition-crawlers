# 用途: 按关键词搜索并抓详情（示例搜 titanic，能搜到已结束的历史比赛）
# 用法: sh scripts/搜索titanic.sh
# 参数:
#   --mode all         先抓列表，再抓每场详情
#   --search titanic   搜索关键词，换成别的词即可搜其他比赛
#   --max-items 5      最多抓 5 场，避免一次抓太多
#   --delay 0.5        每次请求后等待 0.5 秒，避免请求过快被限流

cd /d/Code/kaggle-crawler && python main.py --mode all --search titanic --max-items 5 --delay 0.5
