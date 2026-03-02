#!/usr/bin/env python3
"""
测试bugid生成和字段映射修复
验证不同字段名情况下的bugid存储
"""

import yaml
import sys
import os
from datetime import datetime

# 直接从bug-collector.py导入BugCollector类
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

spec = importlib.util.spec_from_file_location("bug_collector", "bug-collector.py")
bug_collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bug_collector)
BugCollector = bug_collector.BugCollector

class TestBugIdFix:
    """测试bugid修复"""
    
    def __init__(self):
        """初始化"""
        self.collector = BugCollector("config.yaml")
        self.test_bug_info = {
            'bug_id': 'BUG-20260228-TEST',
            'title': '测试Bug：登录页面按钮点击无响应',
            'description': '在登录页面点击提交按钮时，页面没有任何反应，控制台也没有错误信息。',
            'reporter': '测试用户',
            'priority': '中',
            'category': 'UI',
            'created_at': datetime.now().isoformat(),
            'additional_notes': '测试备注'
        }
    
    def test_field_mapping(self):
        """测试字段映射"""
        print("=== 测试字段映射 ===")
        
        # 获取配置的字段映射
        bitable_fields = self.collector.config.get('bitable_fields', {})
        print(f"配置的字段映射: {list(bitable_fields.keys())}")
        
        # 测试format_for_bitable方法
        formatted_fields = self.collector.format_for_bitable(self.test_bug_info)
        print("\n映射后的字段:")
        for field, value in formatted_fields.items():
            print(f"  {field}: {value}")
        
        # 验证bug_id是否被正确映射
        bug_id_fields = ["Bug ID", "国际酒店bug 收集"]
        bug_id_mapped = False
        for field in bug_id_fields:
            if field in formatted_fields and formatted_fields[field] == self.test_bug_info['bug_id']:
                bug_id_mapped = True
                print(f"\n✅ Bug ID 成功映射到字段: {field}")
                break
        
        if not bug_id_mapped:
            print("\n❌ Bug ID 未映射到任何字段")
            # 检查是否使用了其他文本字段
            for field, value in formatted_fields.items():
                if value == self.test_bug_info['bug_id']:
                    print(f"✅ Bug ID 映射到备用字段: {field}")
                    bug_id_mapped = True
                    break
        
        return bug_id_mapped
    
    def test_edge_cases(self):
        """测试边界情况"""
        print("\n=== 测试边界情况 ===")
        
        # 测试1: 模拟没有Bug ID字段的情况
        print("\n测试1: 没有Bug ID字段的情况")
        original_fields = self.collector.config.get('bitable_fields', {})
        
        # 创建临时配置，移除Bug ID相关字段
        temp_config = self.collector.config.copy()
        temp_bitable_fields = {}
        for field, type in original_fields.items():
            if field not in ["Bug ID", "国际酒店bug 收集"]:
                temp_bitable_fields[field] = type
        temp_config['bitable_fields'] = temp_bitable_fields
        
        # 临时修改配置
        self.collector.config = temp_config
        
        # 测试映射
        formatted_fields = self.collector.format_for_bitable(self.test_bug_info)
        print("映射后的字段:")
        for field, value in formatted_fields.items():
            print(f"  {field}: {value}")
        
        # 验证bug_id是否被映射到备用字段
        bug_id_mapped = False
        for field, value in formatted_fields.items():
            if value == self.test_bug_info['bug_id']:
                print(f"✅ Bug ID 映射到备用字段: {field}")
                bug_id_mapped = True
                break
        
        if not bug_id_mapped:
            print("❌ Bug ID 未映射到任何字段")
        
        # 恢复原始配置
        self.collector.config['bitable_fields'] = original_fields
        
        return bug_id_mapped
    
    def run_all_tests(self):
        """运行所有测试"""
        print("bugid生成修复测试")
        print("=" * 50)
        
        test1_passed = self.test_field_mapping()
        test2_passed = self.test_edge_cases()
        
        print("\n" + "=" * 50)
        if test1_passed and test2_passed:
            print("✅ 所有测试通过！bugid生成修复成功")
            return True
        else:
            print("❌ 测试失败！bugid生成修复有问题")
            return False

if __name__ == "__main__":
    test = TestBugIdFix()
    test.run_all_tests()
