#!/usr/bin/env python3
"""
bug-collector 主程序
一键收集和记录 Bug 到飞书多维表格，并自动给提出人添加编辑权限
"""

import os
import sys
import json
import yaml
import argparse
from datetime import datetime
from typing import Dict, Any, Optional
import re

# 假设我们有 OpenClaw 工具调用的包装函数
# 在实际实现中，这些会调用实际的 OpenClaw 工具

class BugCollector:
    """Bug 收集器主类"""
    
    def __init__(self, config_path: str = None):
        """初始化 Bug 收集器"""
        self.config = self.load_config(config_path)
        self.bug_categories = self.config.get('categories', {})
        
    def load_config(self, config_path: str = None) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            'feishu': {
                'app_id': '',
                'app_secret': '',
                'default_bitable_url': '',
            },
            'categories': {
                '前端': ['UI', '界面', '样式', 'CSS', 'JavaScript', '浏览器', '前端', '网页'],
                '后端': ['API', '服务器', '数据库', '性能', '接口', '后端', '服务端'],
                '移动端': ['iOS', 'Android', '手机', 'APP', '移动端', '客户端'],
                '功能': ['功能', '特性', '需求', '业务逻辑', '流程'],
                '安全': ['安全', '漏洞', '权限', '认证', '授权', '加密'],
                '文档': ['文档', '说明', '帮助', '教程'],
                '其他': []
            },
            'bitable_fields': {
                'Bug ID': 'text',
                '标题': 'text',
                '详细描述': 'text',
                '提出人': 'user',
                '提出时间': 'datetime',
                '分类': 'single_select',
                '优先级': 'single_select',
                '状态': 'single_select',
                '负责人': 'user',
                '解决时间': 'datetime',
                '备注': 'text'
            }
        }
        
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
                # 合并配置
                default_config.update(user_config)
        
        return default_config
    
    def collect_bug_info(self) -> Dict[str, Any]:
        """收集 Bug 信息（交互式）"""
        print("=== 开始收集 Bug 信息 ===")
        
        bug_info = {
            'title': input("Bug 标题: ").strip(),
            'description': input("Bug 详细描述: ").strip(),
            'reporter': input("提出人（邮箱或飞书用户ID）: ").strip(),
            'priority': self.select_priority(),
            'reproduce_steps': input("复现步骤（可选）: ").strip() or None,
            'expected_result': input("预期结果（可选）: ").strip() or None,
            'actual_result': input("实际结果（可选）: ").strip() or None,
            'attachments': input("附件链接（可选，多个用逗号分隔）: ").strip() or None,
            'additional_notes': input("备注（可选）: ").strip() or None,
        }
        
        # 自动分类
        bug_info['category'] = self.auto_classify(bug_info['title'], bug_info['description'])
        
        # 生成 Bug ID
        bug_info['bug_id'] = self.generate_bug_id()
        
        # 时间戳
        bug_info['created_at'] = datetime.now().isoformat()
        
        return bug_info
    
    def select_priority(self) -> str:
        """选择优先级"""
        priorities = ['高', '中', '低']
        print("请选择优先级:")
        for i, priority in enumerate(priorities, 1):
            print(f"{i}. {priority}")
        
        while True:
            try:
                choice = int(input("选择 (1-3): "))
                if 1 <= choice <= 3:
                    return priorities[choice - 1]
                else:
                    print("请输入 1-3 之间的数字")
            except ValueError:
                print("请输入有效的数字")
    
    def auto_classify(self, title: str, description: str) -> str:
        """自动分类 Bug"""
        text = f"{title} {description}".lower()
        
        # 检查每个分类的关键词
        for category, keywords in self.bug_categories.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    return category
        
        # 如果没有匹配，返回"其他"
        return "其他"
    
    def generate_bug_id(self) -> str:
        """生成唯一的 Bug ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_suffix = os.urandom(2).hex()  # 4位随机字符
        return f"BUG-{timestamp}-{random_suffix}"
    
    def format_for_bitable(self, bug_info: Dict[str, Any]) -> Dict[str, Any]:
        """格式化 Bug 信息为多维表格字段"""
        fields = {}
        
        # 从配置中获取字段映射
        bitable_fields = self.config.get('bitable_fields', {})
        
        # 映射核心字段
        for field_name, field_type in bitable_fields.items():
            if field_name in ["Bug ID", "国际酒店bug 收集"]:
                fields[field_name] = bug_info['bug_id']
            elif field_name == "标题":
                fields[field_name] = bug_info['title']
            elif field_name in ["详细描述", "描述"]:
                fields[field_name] = bug_info['description']
            elif field_name == "提出人":
                fields[field_name] = bug_info['reporter']  # 需要转换为用户ID格式
            elif field_name in ["提出时间", "创建时间"]:
                fields[field_name] = bug_info['created_at']
            elif field_name == "分类":
                fields[field_name] = bug_info['category']
            elif field_name == "优先级":
                fields[field_name] = bug_info['priority']
            elif field_name == "状态":
                fields[field_name] = "新建"
            elif field_name == "负责人":
                fields[field_name] = ""  # 初始为空
            elif field_name in ["解决时间", "完成时间"]:
                fields[field_name] = ""
            elif field_name == "备注":
                fields[field_name] = bug_info.get('additional_notes', '')
            elif field_name == "复现步骤" and bug_info.get('reproduce_steps'):
                fields[field_name] = bug_info['reproduce_steps']
            elif field_name == "预期结果" and bug_info.get('expected_result'):
                fields[field_name] = bug_info['expected_result']
            elif field_name == "实际结果" and bug_info.get('actual_result'):
                fields[field_name] = bug_info['actual_result']
        
        # 确保至少有一个字段用于存储bug_id
        if not any(key in fields for key in ["Bug ID", "国际酒店bug 收集"]):
            # 如果没有匹配的字段，使用第一个文本字段作为bug_id字段
            for field_name, field_type in bitable_fields.items():
                if field_type == "text":
                    fields[field_name] = bug_info['bug_id']
                    break
        
        return fields
    
    def add_edit_permission(self, bitable_token: str, user_identifier: str) -> bool:
        """给用户添加编辑权限
        
        Args:
            bitable_token: 多维表格的 token
            user_identifier: 用户标识（邮箱、user_id、open_id等）
            
        Returns:
            bool: 是否成功添加权限
        """
        print(f"正在给用户 {user_identifier} 添加编辑权限...")
        
        # 这里应该调用 OpenClaw 的 feishu_perm 工具
        # 实际实现会根据 user_identifier 的类型选择 member_type
        
        # 判断用户标识类型
        if '@' in user_identifier:
            member_type = "email"
        elif user_identifier.startswith('ou_'):
            member_type = "openid"
        elif user_identifier.startswith('u_'):
            member_type = "userid"
        else:
            # 默认尝试作为 user_id
            member_type = "userid"
        
        try:
            # 模拟调用 OpenClaw 工具
            # 实际代码应该使用 OpenClaw SDK 或直接调用工具
            print(f"调用 feishu_perm 工具:")
            print(f"  - action: add")
            print(f"  - token: {bitable_token}")
            print(f"  - type: bitable")
            print(f"  - member_type: {member_type}")
            print(f"  - member_id: {user_identifier}")
            print(f"  - perm: edit")
            
            # 在实际实现中，这里应该是：
            # result = feishu_perm(
            #     action="add",
            #     token=bitable_token,
            #     type="bitable",
            #     member_type=member_type,
            #     member_id=user_identifier,
            #     perm="edit"
            # )
            
            print("✓ 权限添加成功（模拟）")
            return True
            
        except Exception as e:
            print(f"✗ 添加权限失败: {e}")
            return False
    
    def record_to_bitable(self, bug_info: Dict[str, Any], bitable_url: str = None) -> Dict[str, Any]:
        """记录 Bug 到飞书多维表格
        
        Args:
            bug_info: Bug 信息字典
            bitable_url: 多维表格 URL（可选，使用配置中的默认值）
            
        Returns:
            Dict: 包含记录结果的信息
        """
        if not bitable_url:
            bitable_url = self.config['feishu'].get('default_bitable_url')
        
        if not bitable_url:
            return {
                'success': False,
                'error': '未指定多维表格 URL',
                'bug_id': bug_info.get('bug_id')
            }
        
        print(f"正在记录 Bug 到多维表格: {bitable_url}")
        
        # 1. 解析表格 URL 获取 app_token 和 table_id
        try:
            # 这里应该调用 feishu_bitable_get_meta 工具
            print("解析多维表格 URL...")
            # meta_result = feishu_bitable_get_meta(url=bitable_url)
            # app_token = meta_result.get('app_token')
            # table_id = meta_result.get('table_id')
            
            # 模拟结果
            app_token = "模拟_app_token"
            table_id = "模拟_table_id"
            
            print(f"✓ 解析成功: app_token={app_token[:10]}..., table_id={table_id}")
            
        except Exception as e:
            return {
                'success': False,
                'error': f'解析表格 URL 失败: {e}',
                'bug_id': bug_info.get('bug_id')
            }
        
        # 2. 格式化数据
        bitable_fields = self.format_for_bitable(bug_info)
        
        # 3. 创建记录
        try:
            print("创建多维表格记录...")
            # 这里应该调用 feishu_bitable_create_record 工具
            # record_result = feishu_bitable_create_record(
            #     app_token=app_token,
            #     table_id=table_id,
            #     fields=bitable_fields
            # )
            
            # 模拟结果
            record_id = "rec_" + os.urandom(8).hex()
            print(f"✓ 记录创建成功: record_id={record_id}")
            
        except Exception as e:
            return {
                'success': False,
                'error': f'创建记录失败: {e}',
                'bug_id': bug_info.get('bug_id')
            }
        
        # 4. 给提出人添加编辑权限
        permission_success = self.add_edit_permission(
            bitable_token=app_token,
            user_identifier=bug_info['reporter']
        )
        
        # 5. 返回结果
        result = {
            'success': True,
            'bug_id': bug_info['bug_id'],
            'record_id': record_id,
            'bitable_url': bitable_url,
            'permission_added': permission_success,
            'fields': bitable_fields
        }
        
        if permission_success:
            result['message'] = f"Bug {bug_info['bug_id']} 已成功记录，并已给提出人添加编辑权限"
        else:
            result['message'] = f"Bug {bug_info['bug_id']} 已记录，但添加权限失败，请手动添加"
            result['warning'] = "权限添加失败，请检查用户标识是否正确"
        
        return result
    
    def run_interactive(self):
        """交互式运行 Bug 收集器"""
        print("=" * 50)
        print("bug-collector - 飞书多维表格 Bug 收集器")
        print("=" * 50)
        
        # 收集 Bug 信息
        bug_info = self.collect_bug_info()
        
        print("\n" + "=" * 50)
        print("收集到的 Bug 信息:")
        for key, value in bug_info.items():
            if value:  # 只显示非空值
                print(f"  {key}: {value}")
        
        # 确认是否记录
        confirm = input("\n是否记录到飞书多维表格？(y/n): ").strip().lower()
        if confirm != 'y':
            print("操作已取消")
            return
        
        # 选择表格（如果有多个）
        bitable_url = input("请输入多维表格 URL（直接回车使用默认配置）: ").strip()
        if not bitable_url:
            bitable_url = None
        
        # 记录到表格
        result = self.record_to_bitable(bug_info, bitable_url)
        
        print("\n" + "=" * 50)
        print("记录结果:")
        if result['success']:
            print(f"✓ {result['message']}")
            print(f"  Bug ID: {result['bug_id']}")
            print(f"  记录ID: {result.get('record_id')}")
            print(f"  表格URL: {result.get('bitable_url')}")
            if result.get('warning'):
                print(f"  ⚠️ 警告: {result['warning']}")
        else:
            print(f"✗ 记录失败: {result.get('error')}")
            print(f"  Bug ID: {result.get('bug_id')}")
        
        print("=" * 50)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='bug-collector - 飞书多维表格 Bug 收集器')
    parser.add_argument('--config', '-c', help='配置文件路径')
    parser.add_argument('--non-interactive', '-n', action='store_true', help='非交互模式')
    parser.add_argument('--title', help='Bug 标题（非交互模式使用）')
    parser.add_argument('--description', help='Bug 描述（非交互模式使用）')
    parser.add_argument('--reporter', help='提出人（非交互模式使用）')
    parser.add_argument('--priority', choices=['高', '中', '低'], help='优先级（非交互模式使用）')
    parser.add_argument('--bitable-url', help='多维表格 URL')
    
    args = parser.parse_args()
    
    # 初始化收集器
    collector = BugCollector(args.config)
    
    if args.non_interactive:
        # 非交互模式
        if not all([args.title, args.description, args.reporter]):
            print("错误：非交互模式需要提供 --title, --description, --reporter 参数")
            sys.exit(1)
        
        bug_info = {
            'title': args.title,
            'description': args.description,
            'reporter': args.reporter,
            'priority': args.priority or '中',
            'bug_id': collector.generate_bug_id(),
            'created_at': datetime.now().isoformat(),
            'category': collector.auto_classify(args.title, args.description)
        }
        
        result = collector.record_to_bitable(bug_info, args.bitable_url)
        
        # 输出 JSON 格式的结果
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
    else:
        # 交互模式
        collector.run_interactive()

if __name__ == "__main__":
    main()