# 用途: 先抓前2页共20场（含赛题正文），试水用
# 用法: sh scripts/先试20场.sh
# 参数:
#   cd /d/Code/datafountain-crawler  先进入项目目录
#   python                           用系统 python（纯标准库，无需装包）
#   main.py                          主程序入口
#   --mode all                       先抓列表再抓每场详情
#   --max-pages 2                    只抓前2页列表，每页10场，共20场
#   --delay 0.5                      请求间隔基准0.5秒，实际带随机抖动

cd /d/Code/datafountain-crawler && python main.py --mode all --max-pages 2 --delay 0.5
