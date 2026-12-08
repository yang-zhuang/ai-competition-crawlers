# 用途: 只抓百度 AI Studio 赛事清单，不抓正文，最快
# 用法: sh scripts/抓列表.sh
# 参数:
#   cd /d/Code/aistudio-crawler      先进入项目目录
#   python                           用系统 python（纯标准库，无需装包）
#   main.py                          主程序入口
#   --mode list                      只抓列表，不抓详情

cd /d/Code/aistudio-crawler && python main.py --mode list