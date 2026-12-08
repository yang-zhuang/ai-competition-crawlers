# 用途: 用浏览器翻页抓 Kaggle 全站竞赛（几百场，突破API的21场限制）+ 官方API补详情
#       验证码只需人工点一次：首次运行弹窗，之后自动静默（不弹窗、不用再登录）
# 用法: sh scripts/抓全站网页版.sh
# 参数:
#   cd /d/Code/kaggle-crawler  先进入项目目录
#   python                     用 py12 环境的 python（装了 playwright，见 README）
#   main.py                    主程序入口
#   --mode all                 先抓列表，再抓每场详情
#   --source web               列表走浏览器翻页（全站），不是API的21场
#   --delay 0.5                每页之间等待 0.5 秒，避免请求过快
#   --captcha-timeout 180      只有首次弹验证码时才等人点，最多等 180 秒

cd /d/Code/kaggle-crawler && C:/Users/18372/.conda/envs/py12/python.exe main.py --mode all --source web --delay 0.5 --captcha-timeout 180
