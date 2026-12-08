# 用途: 抓 DataFountain 全站竞赛（约370场）及每场赛题正文
# 用法: sh scripts/抓全部比赛.sh
# 参数:
#   cd /d/Code/datafountain-crawler  先进入项目目录
#   python                           用系统 python（纯标准库，无需装包）
#   main.py                          主程序入口
#   --mode all                       先抓列表再抓每场详情
#   --delay 0.5                      请求间隔基准0.5秒，实际带随机抖动

cd /d/Code/datafountain-crawler && python main.py --mode all --delay 0.5
