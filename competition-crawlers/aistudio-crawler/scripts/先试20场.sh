# 用途: 先抓百度 AI Studio 前20场赛事及正文，试水用
# 用法: sh scripts/先试20场.sh
# 参数:
#   cd /d/Code/aistudio-crawler      先进入项目目录
#   python                           用系统 python（纯标准库，无需装包）
#   main.py                          主程序入口
#   --mode all                       先抓列表再抓每场详情
#   --max-items 20                   只抓前20场
#   --delay 0.5                      请求间隔基准0.5秒，实际带随机抖动

cd /d/Code/aistudio-crawler && python main.py --mode all --max-items 20 --delay 0.5