#!/usr/bin/env python3
"""
RSS订阅到Notion自动化脚本
功能：从多个RSS源抓取内容，筛选后写入Notion数据库
"""

import feedparser
import requests
from datetime import datetime, timezone
import time
import json
from pathlib import Path

# ============ 配置区域 ============
# 从环境变量读取敏感信息(安全做法)
import os
NOTION_TOKEN = os.getenv("NOTION_TOKEN", "")  # 从环境变量读取
DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "")  # 从环境变量读取

# 如果没有设置环境变量,报错提示
if not NOTION_TOKEN or not DATABASE_ID:
    print("❌ 错误: 请设置环境变量 NOTION_TOKEN 和 NOTION_DATABASE_ID")
    print("示例:")
    print("  export NOTION_TOKEN='your_token_here'")
    print("  export NOTION_DATABASE_ID='your_database_id_here'")
    exit(1)

# RSS订阅源配置
RSS_FEEDS = {
    "Android": [
        "https://android-developers.googleblog.com/feeds/posts/default",
        "https://www.androidauthority.com/feed/",  # Android Authority
        "https://developer.android.com/feeds/blog-posts.xml",  # Android Developers官方
    ],
    "股市": [
        "https://36kr.com/feed",
        "https://rsshub.app/cls/telegraph",  # 财联社电报
        "https://rsshub.app/jinse",  # 金色财经
        "https://www.huxiu.com/rss/0.xml",  # 虎嗅网
    ],
    "社会": [
        "https://rsshub.app/thepaper/featured",  # 澎湃新闻精选(RSSHub)
        "https://rsshub.app/zhihu/daily",  # 知乎日报
        "https://www.chinanews.com.cn/rss/scroll-news.xml",  # 中国新闻网
        "https://rsshub.app/163/news/rank",  # 网易新闻排行榜
    ]
}

# 筛选关键词（可选，为空则不筛选）
INCLUDE_KEYWORDS = []  # 包含这些词的才保留
EXCLUDE_KEYWORDS = []  # 包含这些词的排除

# 去重记录文件
SEEN_FILE = Path(__file__).parent / "seen_urls.json"

# ============ Notion API配置 ============
NOTION_API_URL = "https://api.notion.com/v1/pages"
HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}


def load_seen_urls():
    """加载已处理的URL列表"""
    if SEEN_FILE.exists():
        try:
            with open(SEEN_FILE, 'r', encoding='utf-8') as f:
                return set(json.load(f))
        except:
            return set()
    return set()


def save_seen_urls(seen_urls):
    """保存已处理的URL列表"""
    with open(SEEN_FILE, 'w', encoding='utf-8') as f:
        json.dump(list(seen_urls), f, ensure_ascii=False, indent=2)


def should_include(title, summary):
    """检查文章是否符合筛选条件"""
    text = f"{title} {summary}".lower()
    
    # 如果设置了包含关键词，必须包含至少一个
    if INCLUDE_KEYWORDS:
        if not any(kw.lower() in text for kw in INCLUDE_KEYWORDS):
            return False
    
    # 如果包含排除关键词，直接排除
    if EXCLUDE_KEYWORDS:
        if any(kw.lower() in text for kw in EXCLUDE_KEYWORDS):
            return False
    
    return True


def parse_date(date_str):
    """解析RSS日期为ISO格式"""
    try:
        if date_str:
            dt = datetime(*time.strptime(date_str, "%a, %d %b %Y %H:%M:%S %Z")[:6])
            return dt.strftime("%Y-%m-%d")
    except:
        pass
    return datetime.now().strftime("%Y-%m-%d")


def add_to_notion(title, category, url, summary, pub_date):
    """添加条目到Notion数据库"""
    
    # 清理摘要（限制长度）
    summary = summary[:500] if summary else "无摘要"
    
    data = {
        "parent": {"database_id": DATABASE_ID},
        "properties": {
            "标题": {
                "title": [
                    {
                        "text": {
                            "content": title[:100]  # Notion标题限制
                        }
                    }
                ]
            },
            "分类": {
                "select": {
                    "name": f"{'🤖 ' if category == 'Android' else '📈 ' if category == '股市' else '📢 '}{ category}"
                }
            },
            "链接": {
                "url": url
            },
            "摘要": {
                "rich_text": [
                    {
                        "text": {
                            "content": summary
                        }
                    }
                ]
            },
            "发布时间": {
                "date": {
                    "start": pub_date
                }
            },
            "已读": {
                "checkbox": False
            }
        }
    }
    
    try:
        response = requests.post(NOTION_API_URL, headers=HEADERS, json=data)
        if response.status_code == 200:
            print(f"✅ 已添加: [{category}] {title[:50]}...")
            return True
        else:
            print(f"❌ 添加失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        return False


def fetch_rss():
    """抓取所有RSS源并处理"""
    seen_urls = load_seen_urls()
    new_items = 0
    
    print(f"\n🚀 开始抓取RSS订阅 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📊 已记录URL数量: {len(seen_urls)}\n")
    
    for category, feeds in RSS_FEEDS.items():
        print(f"\n📂 分类: {category}")
        
        for feed_url in feeds:
            print(f"  ⏳ 正在解析: {feed_url}")
            
            try:
                feed = feedparser.parse(feed_url)
                
                if feed.bozo:
                    print(f"  ⚠️  解析警告: {feed_url}")
                
                for entry in feed.entries[:10]:  # 每个源最多取10条
                    url = entry.get('link', '')
                    
                    # 去重检查
                    if url in seen_urls:
                        continue
                    
                    title = entry.get('title', '无标题')
                    summary = entry.get('summary', entry.get('description', ''))
                    pub_date = parse_date(entry.get('published', ''))
                    
                    # 筛选检查
                    if not should_include(title, summary):
                        continue
                    
                    # 添加到Notion
                    if add_to_notion(title, category, url, summary, pub_date):
                        seen_urls.add(url)
                        new_items += 1
                        time.sleep(0.3)  # 避免API限流
                
                time.sleep(1)  # RSS源之间间隔
                
            except Exception as e:
                print(f"  ❌ 抓取失败: {e}")
    
    # 保存已处理URL
    save_seen_urls(seen_urls)
    
    print(f"\n✨ 完成! 新增 {new_items} 条内容")
    print(f"📝 总计已处理 {len(seen_urls)} 条URL\n")


if __name__ == "__main__":
    fetch_rss()
