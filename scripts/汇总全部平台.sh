# 用途: 汇总六个竞赛平台爬虫的结果，生成统一总表和可点击总索引页到 aggregated-data/
# 用法: 在 AI比赛 根目录执行 sh scripts/汇总全部平台.sh
# 参数: aggregate.py 无需命令行参数，固定读取六个子项目 data/ 并覆盖 aggregated-data/ 三个文件
python aggregate.py
