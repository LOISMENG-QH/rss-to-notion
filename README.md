# 📰 RSS订阅到Notion - 使用指南

## 🎯 功能说明

自动从多个RSS源抓取内容，按分类（Android/股市/社会）写入您的Notion数据库。

## 📦 文件说明

- `rss_to_notion.py` - 主脚本
- `setup_cron.sh` - 定时任务设置脚本
- `requirements.txt` - Python依赖说明
- `.env.example` - 环境变量配置模板
- `.env` - 实际配置文件(本地,不提交到Git)
- `seen_urls.json` - 自动生成，记录已处理的URL（避免重复）

## 🚀 快速开始

### 1. 安装依赖

```bash
pip3 install feedparser requests
```

### 2. 配置环境变量

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置文件,填入真实Token
vim .env  # 或使用其他编辑器
```

在 `.env` 中填入:
```bash
export NOTION_TOKEN="your_notion_token_here"
export NOTION_DATABASE_ID="your_database_id_here"
```

### 3. 测试运行

```bash
# 加载环境变量
source .env

# 运行脚本
python3 rss_to_notion.py
```

首次运行会从各RSS源抓取最新10条，筛选后写入Notion。

### 4. 设置定时任务

```bash
./setup_cron.sh
```

脚本会自动添加每30分钟执行一次的定时任务。

## ⚙️ 自定义配置

编辑 `rss_to_notion.py` 中的配置区域：

### 添加/删除RSS源

```python
RSS_FEEDS = {
    "Android": [
        "https://your-rss-feed.com/feed",  # 添加新源
    ],
    # ... 其他分类
}
```

### 设置筛选关键词

```python
# 只保留包含这些词的文章
INCLUDE_KEYWORDS = ["人工智能", "区块链"]  

# 排除包含这些词的文章
EXCLUDE_KEYWORDS = ["广告", "推广"]
```

留空 `[]` 表示不筛选。

## 📊 查看运行日志

```bash
tail -f rss_cron.log
```

## 🔧 管理定时任务

### 查看当前任务
```bash
crontab -l
```

### 编辑任务
```bash
crontab -e
```

### 删除任务
```bash
crontab -l | grep -v "rss_to_notion.py" | crontab -
```

## 🔒 安全说明

⚠️ **重要**: 
- `.env` 文件包含敏感Token,**不要提交到Git**
- 已在 `.gitignore` 中排除
- 分享代码时使用 `.env.example` 作为模板

## ❓ 常见问题

### Q: 为什么没有新内容？
A: 检查:
1. RSS源是否正常 (浏览器打开RSS链接测试)
2. 是否都是已读过的URL (查看 `seen_urls.json`)
3. 筛选条件是否过严

### Q: Notion字段不匹配？
A: 确保Notion数据库有以下字段：
- 标题 (Title)
- 分类 (Select，选项: 🤖 Android / 📈 股市 / 📢 社会)
- 链接 (URL)
- 摘要 (Text)
- 发布时间 (Date)
- 已读 (Checkbox)

### Q: 如何清空去重记录？
A: 删除 `seen_urls.json` 文件，下次运行会重新抓取

## 🛠️ 高级用法

### 手动指定分类运行

编辑脚本，临时注释掉不需要的分类:

```python
RSS_FEEDS = {
    "Android": [...],  # 保留
    # "股市": [...],   # 注释掉
    # "社会": [...],   # 注释掉
}
```

### 调整抓取数量

修改脚本中的:

```python
for entry in feed.entries[:10]:  # 改为 [:20] 抓取20条
```

### 调整执行频率

修改 `setup_cron.sh` 中的:

```bash
*/30 * * * *   # 每30分钟
# 改为
0 * * * *      # 每小时整点
# 或
0 9,18 * * *   # 每天9点和18点
```

## 📞 贡献

欢迎提交Issue和PR!

## 📄 License

MIT
