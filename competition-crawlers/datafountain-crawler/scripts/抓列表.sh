# 用途: 只抓比赛清单（名称/奖金/队伍数/时间/主办方），不要赛题正文，最快
# 用法: sh scripts/抓列表.sh
# 参数:
#   cd /d/Code/datafountain-crawler  先进入项目目录
#   python                           用系统 python（纯标准库，无需装包）
#   main.py                          主程序入口
#   --mode list                      只抓列表并导出JSON/CSV/HTML索引
#   --delay 0.5                      请求间隔基准0.5秒，实际带随机抖动

cd /d/Code/datafountain-crawler && python main.py --mode list --delay 0.5
