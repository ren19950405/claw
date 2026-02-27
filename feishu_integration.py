#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Feishu集成示例
将群消息关键词提取系统与Feishu集成
"""

import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional

from group_message_monitor import GroupMessageMonitor, GroupMessageDatabase
from keyword_extractor import KeywordExtractor

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeishuMessageReceiver:
    """Feishu消息接收器"""
    
    def __init__(self, monitor: GroupMessageMonitor):
        self.monitor = monitor
        self.extractor = KeywordExtractor()
        
    def process_feishu_message(self, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理Feishu消息
        Args:
            message_data: Feishu消息数据
        Returns:
            处理结果
        """
        try:
            # 提取消息内容
            content = self._extract_content(message_data)
            if not content:
                return {'status': 'skip', 'reason': '空消息'}
            
            # 构建标准消息格式
            standard_message = {
                'message_id': message_data.get('message_id', ''),
                'group_id': message_data.get('chat_id', ''),
                'sender_id': message_data.get('sender', {}).get('sender_id', ''),
                'sender_name': message_data.get('sender', {}).get('name', '未知用户'),
                'content': content,
                'timestamp': message_data.get('create_time', datetime.now().isoformat())
            }
            
            # 添加到监控器
            self.monitor.add_message(standard_message)
            
            # 实时提取关键词
            keywords = self.extractor.extract_keywords_tfidf(content, top_k=5)
            
            return {
                'status': 'success',
                'message_id': standard_message['message_id'],
                'keywords': keywords,
                'processed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"处理Feishu消息失败: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _extract_content(self, message_data: Dict[str, Any]) -> Optional[str]:
        """从Feishu消息中提取文本内容"""
        # Feishu消息可能有多种格式，这里处理常见情况
        
        # 1. 纯文本消息
        if 'text' in message_data:
            return message_data['text']
        
        # 2. 富文本消息
        if 'content' in message_data:
            content = message_data['content']
            if isinstance(content, str):
                return content
            elif isinstance(content, dict):
                # 尝试提取文本
                if 'text' in content:
                    return content['text']
        
        # 3. 文件/图片消息（提取描述）
        if 'file_key' in message_data or 'image_key' in message_data:
            return message_data.get('description', '') or message_data.get('file_name', '')
        
        return None
    
    def generate_daily_report(self, group_id: str, date: str = None) -> Dict[str, Any]:
        """生成日报并格式化为Feishu消息格式"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # 获取日报数据
        report = self.monitor.get_daily_report(date)
        
        if report['status'] != 'success':
            return report
        
        # 格式化为Feishu消息卡片
        summary = report['summary']
        detailed = report['detailed_stats']
        
        # 构建Feishu卡片消息
        feishu_card = {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"📊 群消息日报 - {date}"
                },
                "template": "blue"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"**📈 数据概览**\n"
                                  f"• 总消息数: {summary['total_messages']}\n"
                                  f"• 活跃用户: {summary['active_users']}\n"
                                  f"• 最活跃用户: {summary['most_active_user']}\n"
                                  f"• 高峰时段: {summary['peak_hour']}:00\n"
                                  f"• 热门话题: {summary['top_topic']}"
                    }
                },
                {
                    "tag": "hr"
                }
            ]
        }
        
        # 添加上午活跃用户
        if detailed['user_activity']:
            users_text = "\n".join([
                f"• {user}: {count}条"
                for user, count in list(detailed['user_activity'].items())[:5]
            ])
            feishu_card["elements"].append({
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"**👥 活跃用户 Top 5**\n{users_text}"
                }
            })
        
        # 添加热门关键词
        if detailed['keyword_ranking']:
            keywords_text = "\n".join([
                f"• {keyword}: {count}次"
                for keyword, count in detailed['keyword_ranking'][:5]
            ])
            feishu_card["elements"].append({
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"**🔥 热门关键词 Top 5**\n{keywords_text}"
                }
            })
        
        # 添加时段分布
        hour_dist = detailed.get('hour_distribution', {})
        if hour_dist:
            peak_hours = sorted(hour_dist.items(), key=lambda x: x[1], reverse=True)[:3]
            hours_text = "\n".join([
                f"• {hour}:00: {count}条"
                for hour, count in peak_hours
            ])
            feishu_card["elements"].append({
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"**⏰ 高峰时段 Top 3**\n{hours_text}"
                }
            })
        
        # 添加操作按钮
        feishu_card["elements"].extend([
            {
                "tag": "hr"
            },
            {
                "tag": "action",
                "actions": [
                    {
                        "tag": "button",
                        "text": {
                            "tag": "plain_text",
                            "content": "查看详细报告"
                        },
                        "type": "primary",
                        "url": f"http://localhost:5000/?group={group_id}&date={date}"
                    },
                    {
                        "tag": "button",
                        "text": {
                            "tag": "plain_text",
                            "content": "实时监控"
                        },
                        "type": "default",
                        "url": "http://localhost:5000"
                    }
                ]
            }
        ])
        
        return {
            'status': 'success',
            'date': date,
            'group_id': group_id,
            'feishu_card': feishu_card,
            'raw_report': report
        }
    
    def send_keyword_alert(self, group_id: str, keywords: List[str], threshold: int = 10) -> Dict[str, Any]:
        """发送关键词预警"""
        # 获取关键词统计
        db = GroupMessageDatabase()
        keyword_stats = db.get_top_keywords(group_id, days=1, limit=20)
        
        # 检查是否有超过阈值的关键词
        alerts = []
        for stat in keyword_stats:
            if stat['count'] >= threshold and stat['keyword'] in keywords:
                alerts.append({
                    'keyword': stat['keyword'],
                    'count': stat['count'],
                    'last_seen': stat['last_seen']
                })
        
        if not alerts:
            return {'status': 'no_alert', 'message': '没有触发预警的关键词'}
        
        # 构建预警消息
        alert_text = "🚨 **关键词预警**\n\n"
        for alert in alerts:
            alert_text += f"• **{alert['keyword']}**: 出现 {alert['count']} 次\n"
        
        alert_text += f"\n预警阈值: {threshold}次/天"
        
        feishu_alert = {
            "msg_type": "text",
            "content": {
                "text": alert_text
            }
        }
        
        return {
            'status': 'alert',
            'alerts': alerts,
            'feishu_message': feishu_alert
        }


class FeishuGroupManager:
    """Feishu群组管理"""
    
    def __init__(self):
        self.monitors = {}  # group_id -> monitor
        self.receivers = {}  # group_id -> receiver
        
    def add_group(self, group_id: str, group_name: str = None) -> GroupMessageMonitor:
        """添加群组监控"""
        if group_id in self.monitors:
            return self.monitors[group_id]
        
        # 创建监控器
        monitor = GroupMessageMonitor(group_id)
        monitor.start_monitoring()
        
        # 创建消息接收器
        receiver = FeishuMessageReceiver(monitor)
        
        # 保存
        self.monitors[group_id] = monitor
        self.receivers[group_id] = receiver
        
        logger.info(f"添加群组监控: {group_name or group_id}")
        
        return monitor
    
    def remove_group(self, group_id: str):
        """移除群组监控"""
        if group_id in self.monitors:
            self.monitors[group_id].stop_monitoring()
            del self.monitors[group_id]
            del self.receivers[group_id]
            logger.info(f"移除群组监控: {group_id}")
    
    def process_message(self, group_id: str, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理消息"""
        if group_id not in self.receivers:
            # 自动添加群组
            self.add_group(group_id)
        
        receiver = self.receivers[group_id]
        return receiver.process_feishu_message(message_data)
    
    def get_group_report(self, group_id: str, date: str = None) -> Dict[str, Any]:
        """获取群组报告"""
        if group_id not in self.receivers:
            return {'status': 'error', 'message': '群组未监控'}
        
        receiver = self.receivers[group_id]
        return receiver.generate_daily_report(group_id, date)
    
    def check_alerts(self, group_id: str, keywords: List[str], threshold: int = 10) -> Dict[str, Any]:
        """检查预警"""
        if group_id not in self.receivers:
            return {'status': 'error', 'message': '群组未监控'}
        
        receiver = self.receivers[group_id]
        return receiver.send_keyword_alert(group_id, keywords, threshold)
    
    def list_groups(self) -> List[Dict[str, Any]]:
        """列出所有监控的群组"""
        groups = []
        for group_id, monitor in self.monitors.items():
            # 获取群组统计
            db = GroupMessageDatabase()
            stats = db.get_message_statistics(group_id, days=1)
            
            groups.append({
                'group_id': group_id,
                'is_monitoring': True,
                'message_count': stats['total_messages'],
                'active_users': stats['active_users']
            })
        
        return groups


def demo_integration():
    """演示集成功能"""
    print("=== Feishu集成演示 ===")
    
    # 创建群组管理器
    manager = FeishuGroupManager()
    
    # 添加测试群组
    test_group_id = "oc_5dc275aeabeb34b2369253fbf5762d7d"
    manager.add_group(test_group_id, "测试群组")
    
    # 模拟Feishu消息
    test_messages = [
        {
            'message_id': 'om_001',
            'chat_id': test_group_id,
            'sender': {
                'sender_id': 'ou_001',
                'name': '张三'
            },
            'text': '今天会议讨论人工智能在医疗领域的应用',
            'create_time': datetime.now().isoformat()
        },
        {
            'message_id': 'om_002',
            'chat_id': test_group_id,
            'sender': {
                'sender_id': 'ou_002',
                'name': '李四'
            },
            'text': '机器学习算法需要大量医疗数据进行训练',
            'create_time': datetime.now().isoformat()
        },
        {
            'message_id': 'om_003',
            'chat_id': test_group_id,
            'sender': {
                'sender_id': 'ou_003',
                'name': '王五'
            },
            'text': '深度学习在医学影像分析方面效果显著',
            'create_time': datetime.now().isoformat()
        }
    ]
    
    # 处理消息
    print("\n处理Feishu消息:")
    for msg in test_messages:
        result = manager.process_message(test_group_id, msg)
        print(f"  消息 {msg['message_id']}: {result['status']}")
        if result['status'] == 'success':
            print(f"    提取关键词: {result['keywords']}")
    
    # 等待处理完成
    time.sleep(2)
    
    # 生成日报
    print("\n生成日报:")
    report = manager.get_group_report(test_group_id)
    if report['status'] == 'success':
        print(f"  日期: {report['date']}")
        print(f"  群组: {report['group_id']}")
        print("  Feishu卡片已生成")
        
        # 显示卡片预览
        card = report['feishu_card']
        print(f"  卡片标题: {card['header']['title']['content']}")
        print(f"  元素数量: {len(card['elements'])}")
    
    # 检查预警
    print("\n检查关键词预警:")
    alert_keywords = ['人工智能', '医疗', '学习']
    alerts = manager.check_alerts(test_group_id, alert_keywords, threshold=1)
    
    if alerts['status'] == 'alert':
        print("  触发预警:")
        for alert in alerts['alerts']:
            print(f"    {alert['keyword']}: {alert['count']}次")
    else:
        print(f"  无预警: {alerts['message']}")
    
    # 列出群组
    print("\n监控中的群组:")
    groups = manager.list_groups()
    for group in groups:
        print(f"  {group['group_id']}: {group['message_count']}条消息, {group['active_users']}个活跃用户")
    
    # 清理
    manager.remove_group(test_group_id)
    
    print("\n=== 演示完成 ===")


if __name__ == "__main__":
    demo_integration()