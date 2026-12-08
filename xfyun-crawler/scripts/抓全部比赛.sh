# 用途: 抓讯飞 AI 开发者大赛全站赛事（约672场）及每场赛题正文
# 用法: sh scripts/抓全部比赛.sh
# 参数:
#   cd /d/Code/xfyun-crawler         先进入项目目录
#   python                           用系统 python（纯标准库，无需装包）
#   main.py                          主程序入口
#   --mode all                       先抓列表再抓每场详情
#   --delay 0.5                      请求间隔基准0.5秒，实际带随机抖动

cd /d/Code/xfyun-crawler && python main.py --mode all --delay 0.5