#!/usr/bin/env python3
"""
bug-collector 对话演示脚本
演示如何在OpenClaw对话中使用触发关键词
"""

import yaml
import re
from datetime import datetime

class BugCollectorConversation:
    """Bug收集器对话处理类"""
    
    def __init__(self, config_path="config.yaml"):
        """初始化"""
        self.config = self.load_config(config_path)
        self.triggers = self.config.get('triggers', {})
        self.keywords = self.triggers.get('keywords', [])
        self.match_mode = self.triggers.get('match_mode', 'contains')
    
    def load_config(self, config_path):
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def should_trigger(self, message):
        """检查消息是否应该触发bug收集"""
        message_lower = message.lower()
        
        for keyword in self.keywords:
            keyword_lower = keyword.lower()
            
            if self.match_mode == 'exact':
                if message_lower == keyword_lower:
                    return True
            else:  # contains
                if keyword_lower in message_lower:
                    return True
        
        return False
    
    def extract_bug_info(self, message):
        """从消息中提取Bug信息（简单版本）"""
        # 在实际实现中，这里会有更复杂的自然语言处理
        bug_info = {
            'title': '',
            'description': message,
            'reporter': '用户',
            'category': '其他',
            'priority': '中',
            'status': '待处理',
            'created_at': datetime.now().isoformat()
        }
        
        # 简单提取标题（取前50个字符）
        if len(message) > 50:
            bug_info['title'] = message[:47] + "..."
        else:
            bug_info['title'] = message
        
        # 简单分类（基于关键词）
        text_lower = message.lower()
        categories = self.config.get('categories', {})
        
        for category, keywords in categories.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    bug_info['category'] = category
                    break
            if bug_info['category'] != '其他':
                break
        
        return bug_info
    
    def format_response(self, bug_info):
        """格式化响应消息"""
        return f"""✅ Bug已记录！

**Bug信息：**
- 标题：{bug_info['title']}
- 分类：{bug_info['category']}
- 优先级：{bug_info['priority']}
- 状态：{bug_info['status']}
- 提出人：{bug_info['reporter']}
- 时间：{bug_info['created_at'][:19]}

Bug已保存到飞书多维表格，负责人将尽快处理。"""

    def process_message(self, message):
        """处理用户消息"""
        print(f"用户: {message}")
        
        # 检查是否触发bug收集
        if self.should_trigger(message):
            print("助手: 检测到Bug报告，正在处理...")
            
            # 提取Bug信息
            bug_info = self.extract_bug_info(message)
            
            # 生成响应
            response = self.format_response(bug_info)
            print(f"助手: {response}")
            
            # 在实际实现中，这里会调用feishu_bitable_create_record
            print(f"[系统] 正在创建Bug记录到飞书表格...")
            
            # 模拟创建记录
            bug_id = f"BUG-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            print(f"[系统] Bug记录创建成功！ID: {bug_id}")
            
            return {
                'triggered': True,
                'bug_info': bug_info,
                'response': response,
                'bug_id': bug_id
            }
        else:
            print("助手: 这不是Bug报告，继续正常对话...")
            return {'triggered': False}

def demo_conversations():
    """演示对话场景"""
    print("=" * 60)
    print("bug-collector 对话演示")
    print("=" * 60)
    
    collector = BugCollectorConversation()
    
    # 演示对话场景
    scenarios = [
        "一键bug：登录页面按钮点击无响应",
        "提交bug，API响应太慢了",
        "报告bug，用户密码没有加密",
        "bug收集：数据库连接失败",
        "记录一个bug，页面布局错乱",
        "今天天气怎么样？",
        "帮我查一下资料",
        "bug：新增功能无法保存数据",
        "缺陷：搜索功能返回错误结果",
        "问题：移动端显示不正常",
    ]
    
    for i, message in enumerate(scenarios, 1):
        print(f"\n场景 {i}:")
        print("-" * 40)
        result = collector.process_message(message)
        
        if result['triggered']:
            print(f"[触发] 关键词: {collector.keywords}")
            print(f"[提取] 分类: {result['bug_info']['category']}")
        else:
            print(f"[未触发] 继续正常对话")
        
        print("-" * 40)
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
    
    # 显示配置信息
    print("\n配置摘要:")
    print(f"- 触发关键词: {collector.keywords}")
    print(f"- 匹配模式: {collector.match_mode}")
    print(f"- 分类数量: {len(collector.config.get('categories', {}))}")
    
    # 测试消息
    print("\n测试消息匹配:")
    test_messages = [
        "一键bug测试",
        "我要提交bug",
        "bug报告来了",
        "记录bug信息",
        "普通聊天消息"
    ]
    
    for msg in test_messages:
        triggered = collector.should_trigger(msg)
        status = "✅ 触发" if triggered else "❌ 不触发"
        print(f"  {status}: '{msg}'")

if __name__ == "__main__":
    demo_conversations()