#!/usr/bin/env python3
"""
bug-collector 功能测试脚本
测试飞书多维表格的Bug记录功能
"""

import yaml
import json
from datetime import datetime

def test_config():
    """测试配置文件加载"""
    print("=== 测试配置文件 ===")
    
    config_path = "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    print("配置加载成功:")
    print(f"- 飞书App ID: {config['feishu']['app_id'][:10]}...")
    print(f"- 表格URL: {config['feishu']['default_bitable_url']}")
    print(f"- 分类数量: {len(config['categories'])}")
    print(f"- 字段映射: {list(config['bitable_fields'].keys())}")
    
    return config

def test_bug_info_generation():
    """测试Bug信息生成"""
    print("\n=== 测试Bug信息生成 ===")
    
    # 模拟Bug信息
    bug_info = {
        'bug_id': f"BUG-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        'title': '测试Bug：登录页面按钮点击无响应',
        'description': '在登录页面点击提交按钮时，页面没有任何反应，控制台也没有错误信息。',
        'reporter': '测试用户',
        'category': 'UI',
        'priority': '中',
        'status': '待处理',
        'created_at': datetime.now().isoformat(),
        'additional_notes': '需要在Chrome和Firefox浏览器上都测试'
    }
    
    print("生成的Bug信息:")
    for key, value in bug_info.items():
        print(f"  {key}: {value}")
    
    return bug_info

def test_field_mapping(config, bug_info):
    """测试字段映射"""
    print("\n=== 测试字段映射 ===")
    
    # 根据配置文件中的字段映射格式化Bug信息
    bitable_fields = config['bitable_fields']
    
    fields = {}
    for config_field, field_type in bitable_fields.items():
        # 简单映射（实际实现中需要更复杂的逻辑）
        if config_field == "国际酒店bug 收集":
            fields[config_field] = bug_info['bug_id']
        elif config_field == "标题":
            fields[config_field] = bug_info['title']
        elif config_field == "描述":
            fields[config_field] = bug_info['description']
        elif config_field == "提出人":
            fields[config_field] = bug_info['reporter']
        elif config_field == "创建时间":
            fields[config_field] = bug_info['created_at']
        elif config_field == "分类":
            fields[config_field] = bug_info['category']
        elif config_field == "优先级":
            fields[config_field] = bug_info['priority']
        elif config_field == "状态":
            fields[config_field] = bug_info['status']
        elif config_field == "负责人":
            fields[config_field] = "待分配"
    
    print("映射后的字段:")
    for field, value in fields.items():
        print(f"  {field}: {value}")
    
    return fields

def test_auto_classification(config):
    """测试自动分类"""
    print("\n=== 测试自动分类 ===")
    
    test_cases = [
        ("登录页面按钮点击无响应", "UI相关的问题"),
        ("API响应时间超过5秒", "性能问题"),
        ("用户密码未加密存储", "安全问题"),
        ("新增用户注册功能", "功能需求"),
        ("数据库连接失败", "数据问题"),
    ]
    
    categories = config['categories']
    
    for title, description in test_cases:
        text = f"{title} {description}".lower()
        category = "其他"
        
        for cat_name, keywords in categories.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    category = cat_name
                    break
            if category != "其他":
                break
        
        print(f"标题: {title}")
        print(f"描述: {description}")
        print(f"分类: {category}")
        print()

def test_trigger_keywords(config):
    """测试触发关键词"""
    print("\n=== 测试触发关键词 ===")
    
    if 'triggers' in config:
        keywords = config['triggers'].get('keywords', [])
        match_mode = config['triggers'].get('match_mode', 'contains')
        fuzzy_match = config['triggers'].get('fuzzy_match', True)
        
        print(f"触发关键词: {keywords}")
        print(f"匹配模式: {match_mode}")
        print(f"模糊匹配: {fuzzy_match}")
        
        # 测试用例
        test_messages = [
            "一键bug",
            "提交bug",
            "我要提交bug",
            "记录一个bug",
            "bug报告",
            "一键bug收集",
            "提交bug报告",
            "报告bug",
            "bug收集",
            "其他消息"
        ]
        
        print("\n关键词匹配测试:")
        for message in test_messages:
            matched = False
            for keyword in keywords:
                if match_mode == 'exact':
                    if message == keyword:
                        matched = True
                        break
                else:  # contains
                    if keyword in message:
                        matched = True
                        break
            
            status = "✅ 触发" if matched else "❌ 不触发"
            print(f"  {status}: '{message}'")
    else:
        print("未配置触发关键词")

def main():
    """主测试函数"""
    print("bug-collector 功能测试")
    print("=" * 50)
    
    try:
        # 测试1: 配置文件
        config = test_config()
        
        # 测试2: Bug信息生成
        bug_info = test_bug_info_generation()
        
        # 测试3: 字段映射
        fields = test_field_mapping(config, bug_info)
        
        # 测试4: 自动分类
        test_auto_classification(config)
        
        # 测试5: 触发关键词
        test_trigger_keywords(config)
        
        print("\n✅ 所有测试完成！")
        print("\n下一步:")
        print("1. 使用 feishu_bitable_create_record 创建实际Bug记录")
        print("2. 测试权限自动添加功能")
        print("3. 集成到OpenClaw对话流程中")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()