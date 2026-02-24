#!/bin/bash
# RSS订阅Notion - 定时任务设置脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="python3"
SCRIPT_PATH="$SCRIPT_DIR/rss_to_notion.py"

echo "🔧 配置定时任务(每30分钟执行一次)"
echo "脚本路径: $SCRIPT_PATH"
echo ""

# 检查.env文件
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "❌ 错误: 未找到 .env 配置文件"
    echo "请先复制 .env.example 为 .env 并配置Token"
    exit 1
fi

# 检查crontab是否存在
if ! command -v crontab &> /dev/null; then
    echo "❌ 错误: 系统未安装crontab"
    echo "请先安装cron服务"
    exit 1
fi

# 生成crontab条目(加载环境变量)
CRON_JOB="*/30 * * * * cd $SCRIPT_DIR && source .env && $PYTHON_BIN $SCRIPT_PATH >> $SCRIPT_DIR/rss_cron.log 2>&1"

echo "即将添加以下定时任务:"
echo "$CRON_JOB"
echo ""

read -p "确认添加? (y/n): " confirm
if [ "$confirm" != "y" ]; then
    echo "❌ 已取消"
    exit 0
fi

# 添加到crontab
(crontab -l 2>/dev/null | grep -v "$SCRIPT_PATH"; echo "$CRON_JOB") | crontab -

if [ $? -eq 0 ]; then
    echo "✅ 定时任务已添加!"
    echo ""
    echo "📋 当前定时任务列表:"
    crontab -l | grep "$SCRIPT_PATH"
    echo ""
    echo "📝 日志文件: $SCRIPT_DIR/rss_cron.log"
    echo "🔍 查看日志: tail -f $SCRIPT_DIR/rss_cron.log"
    echo ""
    echo "⏰ 任务说明: 每30分钟(每小时的0分和30分)执行一次"
else
    echo "❌ 添加失败"
    exit 1
fi
