#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
群消息监控与关键词提取系统
支持实时监控和历史分析
"""

import json
import time
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from keyword_extractor import KeywordExtractor
import threading
import queue
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GroupMessageDatabase:
    """群消息数据库管理"""
    
    def __init__(self, db_path: str = "group_messages.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建消息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT UNIQUE,
                group_id TEXT,
                sender_id TEXT,
                sender_name TEXT,
                content TEXT,
                timestamp DATETIME,
                extracted_keywords TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建关键词统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keyword_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT,
                group_id TEXT,
                count INTEGER DEFAULT 1,
                last_seen DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_group ON messages(group_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_time ON messages(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_keywords_group ON keyword_stats(group_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_keywords_word ON keyword_stats(keyword)')
        
        conn.commit()
        conn.close()
    
    def save_message(self, message_data: Dict[str, Any]):
        """保存消息到数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO messages 
                (message_id, group_id, sender_id, sender_name, content, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                message_data.get('message_id'),
                message_data.get('group_id'),
                message_data.get('sender_id'),
                message_data.get('sender_name'),
                message_data.get('content'),
                message_data.get('timestamp')
            ))
            
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            logger.error(f"保存消息失败: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
    
    def update_message_keywords(self, message_id: str, keywords: List[str]):
        """更新消息的关键词"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            keywords_json = json.dumps(keywords, ensure_ascii=False)
            cursor.execute('''
                UPDATE messages 
                SET extracted_keywords = ?
                WHERE message_id = ?
            ''', (keywords_json, message_id))
            
            # 更新关键词统计
            for keyword in keywords:
                cursor.execute('''
                    INSERT INTO keyword_stats (keyword, group_id, count, last_seen)
                    VALUES (?, ?, 1, CURRENT_TIMESTAMP)
                    ON CONFLICT(keyword, group_id) DO UPDATE SET
                    count = count + 1,
                    last_seen = CURRENT_TIMESTAMP
                ''', (keyword, self.get_group_id_by_message(message_id)))
            
            conn.commit()
        except Exception as e:
            logger.error(f"更新关键词失败: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def get_group_id_by_message(self, message_id: str) -> Optional[str]:
        """通过消息ID获取群ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT group_id FROM messages WHERE message_id = ?', (message_id,))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
    
    def get_recent_messages(self, group_id: str, hours: int = 24, limit: int = 100) -> List[Dict[str, Any]]:
        """获取最近的消息"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        time_threshold = datetime.now() - timedelta(hours=hours)
        
        cursor.execute('''
            SELECT * FROM messages 
            WHERE group_id = ? AND timestamp >= ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (group_id, time_threshold.isoformat(), limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_top_keywords(self, group_id: str, days: int = 7, limit: int = 20) -> List[Dict[str, Any]]:
        """获取热门关键词"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        time_threshold = datetime.now() - timedelta(days=days)
        
        cursor.execute('''
            SELECT keyword, SUM(count) as total_count, MAX(last_seen) as last_seen
            FROM keyword_stats 
            WHERE group_id = ? AND last_seen >= ?
            GROUP BY keyword
            ORDER BY total_count DESC
            LIMIT ?
        ''', (group_id, time_threshold.isoformat(), limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'keyword': row[0],
                'count': row[1],
                'last_seen': row[2]
            })
        
        conn.close()
        return results
    
    def get_message_statistics(self, group_id: str, days: int = 7) -> Dict[str, Any]:
        """获取消息统计"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        time_threshold = datetime.now() - timedelta(days=days)
        
        # 总消息数
        cursor.execute('''
            SELECT COUNT(*) FROM messages 
            WHERE group_id = ? AND timestamp >= ?
        ''', (group_id, time_threshold.isoformat()))
        total_messages = cursor.fetchone()[0]
        
        # 活跃用户数
        cursor.execute('''
            SELECT COUNT(DISTINCT sender_id) FROM messages 
            WHERE group_id = ? AND timestamp >= ?
        ''', (group_id, time_threshold.isoformat()))
        active_users = cursor.fetchone()[0]
        
        # 时间段分布
        cursor.execute('''
            SELECT strftime('%H', timestamp) as hour, COUNT(*) as count
            FROM messages 
            WHERE group_id = ? AND timestamp >= ?
            GROUP BY hour
            ORDER BY hour
        ''', (group_id, time_threshold.isoformat()))
        
        hour_distribution = {}
        for row in cursor.fetchall():
            hour_distribution[int(row[0])] = row[1]
        
        conn.close()
        
        return {
            'total_messages': total_messages,
            'active_users': active_users,
            'hour_distribution': hour_distribution,
            'period_days': days
        }


class GroupMessageMonitor:
    """群消息监控器"""
    
    def __init__(self, group_id: str):
        self.group_id = group_id
        self.db = GroupMessageDatabase()
        self.extractor = KeywordExtractor()
        self.message_queue = queue.Queue()
        self.is_running = False
        
    def start_monitoring(self):
        """开始监控"""
        self.is_running = True
        self.processor_thread = threading.Thread(target=self._process_messages)
        self.processor_thread.daemon = True
        self.processor_thread.start()
        logger.info(f"开始监控群组: {self.group_id}")
    
    def stop_monitoring(self):
        """停止监控"""
        self.is_running = False
        if hasattr(self, 'processor_thread'):
            self.processor_thread.join(timeout=5)
        logger.info(f"停止监控群组: {self.group_id}")
    
    def add_message(self, message_data: Dict[str, Any]):
        """添加消息到处理队列"""
        # 确保消息属于当前群组
        if message_data.get('group_id') != self.group_id:
            return
        
        self.message_queue.put(message_data)
    
    def _process_messages(self):
        """处理消息队列"""
        while self.is_running:
            try:
                # 非阻塞获取消息
                message_data = self.message_queue.get(timeout=1)
                
                # 保存消息到数据库
                message_id = self.db.save_message(message_data)
                
                if message_id:
                    # 提取关键词
                    content = message_data.get('content', '')
                    if content and len(content.strip()) > 2:
                        keywords = self.extractor.extract_keywords_tfidf(content, top_k=5)
                        
                        # 更新数据库
                        self.db.update_message_keywords(
                            message_data.get('message_id'),
                            keywords
                        )
                        
                        logger.debug(f"处理消息 {message_data.get('message_id')}: 提取到关键词 {keywords}")
                
                self.message_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"处理消息时出错: {e}")
    
    def get_realtime_analysis(self, hours: int = 1) -> Dict[str, Any]:
        """获取实时分析"""
        messages = self.db.get_recent_messages(self.group_id, hours=hours)
        
        if not messages:
            return {
                'status': 'no_data',
                'message': f'最近{hours}小时内没有消息'
            }
        
        # 提取所有消息内容
        contents = [msg['content'] for msg in messages if msg.get('content')]
        
        # 关键词分析
        keyword_result = self.extractor.extract_from_messages(contents, method='tfidf', top_k=10)
        
        # 话题趋势
        trends = self.extractor.analyze_topic_trends(contents)
        
        # 词云数据
        wordcloud_data = self.extractor.generate_wordcloud_data(contents, top_n=20)
        
        return {
            'status': 'success',
            'period_hours': hours,
            'total_messages': len(messages),
            'keyword_analysis': keyword_result,
            'topic_trends': trends,
            'wordcloud_data': wordcloud_data,
            'sample_messages': messages[:5]  # 返回前5条消息作为示例
        }
    
    def get_daily_report(self, date: str = None) -> Dict[str, Any]:
        """获取日报"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # 获取当天的消息
        start_time = f"{date} 00:00:00"
        end_time = f"{date} 23:59:59"
        
        conn = sqlite3.connect(self.db.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM messages 
            WHERE group_id = ? AND timestamp BETWEEN ? AND ?
            ORDER BY timestamp
        ''', (self.group_id, start_time, end_time))
        
        messages = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        if not messages:
            return {
                'date': date,
                'status': 'no_data',
                'message': '当天没有消息'
            }
        
        # 分析数据
        contents = [msg['content'] for msg in messages if msg.get('content')]
        
        # 关键词分析
        keyword_result = self.extractor.extract_from_messages(contents, method='tfidf', top_k=15)
        
        # 活跃用户
        active_users = {}
        for msg in messages:
            sender = msg.get('sender_name', '未知用户')
            active_users[sender] = active_users.get(sender, 0) + 1
        
        # 时间段分析
        hour_stats = {}
        for msg in messages:
            try:
                hour = datetime.fromisoformat(msg['timestamp']).hour
                hour_stats[hour] = hour_stats.get(hour, 0) + 1
            except:
                pass
        
        # 热门话题
        top_keywords = [kw for kw, _ in keyword_result['top_keywords'][:5]]
        
        return {
            'date': date,
            'status': 'success',
            'summary': {
                'total_messages': len(messages),
                'active_users': len(active_users),
                'most_active_user': max(active_users.items(), key=lambda x: x[1])[0] if active_users else '无',
                'peak_hour': max(hour_stats.items(), key=lambda x: x[1])[0] if hour_stats else '无',
                'top_topic': top_keywords[0] if top_keywords else '无'
            },
            'detailed_stats': {
                'user_activity': dict(sorted(active_users.items(), key=lambda x: x[1], reverse=True)[:10]),
                'hour_distribution': dict(sorted(hour_stats.items())),
                'keyword_ranking': keyword_result['top_keywords']
            }
        }


def demo_usage():
    """演示使用方法"""
    print("=== 群消息关键词提取系统演示 ===")
    
    # 创建监控器
    group_id = "test_group_001"
    monitor = GroupMessageMonitor(group_id)
    
    # 模拟一些消息
    test_messages = [
        {
            'message_id': 'msg_001',
            'group_id': group_id,
            'sender_id': 'user_001',
            'sender_name': '张三',
            'content': '今天天气真好，适合户外运动',
            'timestamp': datetime.now().isoformat()
        },
        {
            'message_id': 'msg_002',
            'group_id': group_id,
            'sender_id': 'user_002',
            'sender_name': '李四',
            'content': '我打算去公园跑步，有人一起吗？',
            'timestamp': datetime.now().isoformat()
        },
        {
            'message_id': 'msg_003',
            'group_id': group_id,
            'sender_id': 'user_003',
            'sender_name': '王五',
            'content': '公园最近在装修，跑步道关闭了',
            'timestamp': datetime.now().isoformat()
        },
        {
            'message_id': 'msg_004',
            'group_id': group_id,
            'sender_id': 'user_001',
            'sender_name': '张三',
            'content': '那我们去健身房吧，我知道一家不错的',
            'timestamp': datetime.now().isoformat()
        },
        {
            'message_id': 'msg_005',
            'group_id': group_id,
            'sender_id': 'user_004',
            'sender_name': '赵六',
            'content': '健身房太贵了，我还是在家做瑜伽',
            'timestamp': datetime.now().isoformat()
        }
    ]
    
    # 启动监控
    monitor.start_monitoring()
    
    # 添加测试消息
    for msg in test_messages:
        monitor.add_message(msg)
        time.sleep(0.1)  # 模拟实时到达
    
    # 等待处理完成
    time.sleep(2)
    
    # 获取实时分析
    print("\n=== 实时分析（最近1小时）===")
    realtime = monitor.get_realtime_analysis(hours=1)
    if realtime['status'] == 'success':
        print(f"消息总数: {realtime['total_messages']}")
        print("热门关键词:")
        for keyword, count in realtime['keyword_analysis']['top_keywords']:
            print(f"  {keyword}: {count}次")
    
    # 获取日报
    print("\n=== 日报 ===")
    today = datetime.now().strftime('%Y-%m-%d')
    daily_report = monitor.get_daily_report(today)
    
    if daily_report['status'] == 'success':
        summary = daily_report['summary']
        print(f"日期: {daily_report['date']}")
        print(f"总消息数: {summary['total_messages']}")
        print(f"活跃用户数: {summary['active_users']}")
        print(f"最活跃用户: {summary['most_active_user']}")
        print(f"高峰时段: {summary['peak_hour']}点")
        print(f"热门话题: {summary['top_topic']}")
    
    # 停止监控
    monitor.stop_monitoring()
    
    print("\n=== 数据库查询演示 ===")
    
    # 从数据库获取统计数据
    stats = monitor.db.get_message_statistics(group_id, days=1)
    print(f"消息统计（最近1天）:")
    print(f"  总消息数: {stats['total_messages']}")
    print(f"  活跃用户: {stats['active_users']}")
    
    # 获取热门关键词
    top_keywords = monitor.db.get_top_keywords(group_id, days=1, limit=5)
    print("  热门关键词:")
    for item in top_keywords:
        print(f"    {item['keyword']}: {item['count']}次")


if __name__ == "__main__":
    demo_usage()