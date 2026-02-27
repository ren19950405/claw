#!/usr/bin/env python3
"""
生成用户身份接口测试数据
"""

import json
from datetime import datetime, timedelta

def generate_identity_data(identity_type):
    """生成身份数据"""
    base_data = {
        "R1": {"name": "初级用户", "description": "基础访问权限", "level": 1},
        "R2": {"name": "普通用户", "description": "标准用户权限", "level": 2},
        "R3": {"name": "高级用户", "description": "增强功能权限", "level": 3},
        "R4": {"name": "专业用户", "description": "专业工具权限", "level": 4},
        "R5": {"name": "专家用户", "description": "专家级权限", "level": 5},
        "R6": {"name": "资深用户", "description": "资深用户权限", "level": 6},
        "R7": {"name": "特权用户", "description": "新增特权用户，具有读写管理权限", "level": 7},
        "R8": {"name": "系统管理员", "description": "新增系统管理员，具有完全管理权限", "level": 8},
        "管理员": {"name": "超级管理员", "description": "系统超级管理员", "level": 9},
        "访客": {"name": "访客用户", "description": "只读访客权限", "level": 0}
    }
    
    permissions_map = {
        "R1": ["read"],
        "R2": ["read", "basic_write"],
        "R3": ["read", "write", "export"],
        "R4": ["read", "write", "export", "analyze"],
        "R5": ["read", "write", "export", "analyze", "configure"],
        "R6": ["read", "write", "export", "analyze", "configure", "approve"],
        "R7": ["read", "write", "manage_data", "generate_reports"],  # 新增权限
        "R8": ["read", "write", "delete", "manage_users", "system_config"],  # 新增权限
        "管理员": ["read", "write", "delete", "manage_all", "system_admin"],
        "访客": ["read"]
    }
    
    created_at = datetime.now() - timedelta(days=30)
    updated_at = datetime.now() - timedelta(days=1) if identity_type in ["R7", "R8"] else created_at
    
    data = {
        "identity": identity_type,
        "name": base_data[identity_type]["name"],
        "description": base_data[identity_type]["description"],
        "level": base_data[identity_type]["level"],
        "permissions": permissions_map[identity_type],
        "created_at": created_at.isoformat() + "Z",
        "updated_at": updated_at.isoformat() + "Z",
        "is_active": True,
        "max_sessions": 5 if identity_type in ["R7", "R8"] else 3,
        "features": get_features(identity_type)
    }
    
    return data

def get_features(identity_type):
    """获取身份特性"""
    features = {
        "R7": ["data_management", "report_generation", "api_access", "bulk_operations"],
        "R8": ["user_management", "system_settings", "audit_logs", "backup_restore", "all_features"],
        "管理员": ["all_features", "system_admin"],
    }
    
    default_features = ["basic_access", "view_data"]
    if identity_type in features:
        return default_features + features[identity_type]
    elif identity_type == "访客":
        return ["basic_access"]
    else:
        return default_features + ["standard_features"]

def generate_test_cases():
    """生成测试用例"""
    test_cases = []
    
    # R7相关测试用例
    test_cases.append({
        "id": "TC-R7-001",
        "name": "R7身份正常查询",
        "method": "GET",
        "url": "/api/v2/users/identities/R7",
        "headers": {
            "Authorization": "Bearer valid_token_r7",
            "Accept": "application/json"
        },
        "expected_status": 200,
        "expected_response": generate_identity_data("R7"),
        "description": "验证R7身份信息正确返回"
    })
    
    test_cases.append({
        "id": "TC-R7-002",
        "name": "R7身份权限验证",
        "method": "GET",
        "url": "/api/v2/users/permissions/R7",
        "headers": {
            "Authorization": "Bearer valid_token_r7"
        },
        "expected_status": 200,
        "expected_response": {
            "permissions": ["read", "write", "manage_data", "generate_reports"],
            "can_delete": False,
            "can_manage_users": False
        },
        "description": "验证R7身份权限配置正确"
    })
    
    # R8相关测试用例
    test_cases.append({
        "id": "TC-R8-001",
        "name": "R8身份正常查询",
        "method": "GET",
        "url": "/api/v2/users/identities/R8",
        "headers": {
            "Authorization": "Bearer valid_token_r8",
            "Accept": "application/json"
        },
        "expected_status": 200,
        "expected_response": generate_identity_data("R8"),
        "description": "验证R8身份信息正确返回"
    })
    
    test_cases.append({
        "id": "TC-R8-002",
        "name": "R8身份删除操作",
        "method": "DELETE",
        "url": "/api/v2/users/data/123",
        "headers": {
            "Authorization": "Bearer valid_token_r8"
        },
        "expected_status": 204,
        "expected_response": None,
        "description": "验证R8身份具有删除权限"
    })
    
    # 错误测试用例
    test_cases.append({
        "id": "TC-ERR-001",
        "name": "无效身份查询",
        "method": "GET",
        "url": "/api/v2/users/identities/R9",
        "headers": {
            "Authorization": "Bearer valid_token"
        },
        "expected_status": 404,
        "expected_response": {
            "error": "身份类型不存在",
            "code": "IDENTITY_NOT_FOUND",
            "message": "请求的身份类型R9不存在"
        },
        "description": "验证查询不存在的身份返回404错误"
    })
    
    test_cases.append({
        "id": "TC-ERR-002",
        "name": "权限不足访问R8",
        "method": "GET",
        "url": "/api/v2/users/identities/R8",
        "headers": {
            "Authorization": "Bearer low_privilege_token"
        },
        "expected_status": 403,
        "expected_response": {
            "error": "权限不足",
            "code": "INSUFFICIENT_PERMISSIONS",
            "message": "当前用户无权访问R8身份信息"
        },
        "description": "验证低权限用户无法访问R8身份"
    })
    
    # 批量查询测试用例
    test_cases.append({
        "id": "TC-BATCH-001",
        "name": "批量查询所有身份",
        "method": "GET",
        "url": "/api/v2/users/identities",
        "headers": {
            "Authorization": "Bearer admin_token",
            "Accept": "application/json"
        },
        "expected_status": 200,
        "expected_response": {
            "identities": [generate_identity_data(id_type) for id_type in 
                          ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "管理员", "访客"]],
            "total": 10,
            "page": 1,
            "page_size": 20
        },
        "description": "验证批量查询包含所有身份类型"
    })
    
    test_cases.append({
        "id": "TC-BATCH-002",
        "name": "过滤查询R7和R8",
        "method": "GET",
        "url": "/api/v2/users/identities?types=R7,R8",
        "headers": {
            "Authorization": "Bearer valid_token"
        },
        "expected_status": 200,
        "expected_response": {
            "identities": [generate_identity_data("R7"), generate_identity_data("R8")],
            "total": 2
        },
        "description": "验证过滤查询只返回R7和R8身份"
    })
    
    return test_cases

def generate_performance_scenarios():
    """生成性能测试场景"""
    scenarios = [
        {
            "name": "单用户查询R7身份",
            "concurrent_users": 1,
            "duration_seconds": 60,
            "requests": [
                {"method": "GET", "url": "/api/v2/users/identities/R7"}
            ],
            "expected_avg_response_time": 100,
            "expected_success_rate": 99.9
        },
        {
            "name": "多用户混合查询",
            "concurrent_users": 50,
            "duration_seconds": 300,
            "requests": [
                {"method": "GET", "url": "/api/v2/users/identities/R7", "weight": 40},
                {"method": "GET", "url": "/api/v2/users/identities/R8", "weight": 40},
                {"method": "GET", "url": "/api/v2/users/identities", "weight": 20}
            ],
            "expected_avg_response_time": 200,
            "expected_success_rate": 99.5
        },
        {
            "name": "高并发身份列表查询",
            "concurrent_users": 100,
            "duration_seconds": 180,
            "requests": [
                {"method": "GET", "url": "/api/v2/users/identities"}
            ],
            "expected_avg_response_time": 300,
            "expected_success_rate": 99.0
        }
    ]
    return scenarios

def main():
    """主函数"""
    print("=== 用户身份接口测试数据生成 ===")
    print("\n1. 身份数据示例:")
    
    print("\nR7身份数据:")
    print(json.dumps(generate_identity_data("R7"), indent=2, ensure_ascii=False))
    
    print("\nR8身份数据:")
    print(json.dumps(generate_identity_data("R8"), indent=2, ensure_ascii=False))
    
    print("\n2. 测试用例统计:")
    test_cases = generate_test_cases()
    print(f"共生成 {len(test_cases)} 个测试用例")
    
    # 按身份类型统计
    r7_cases = [tc for tc in test_cases if "R7" in tc["id"]]
    r8_cases = [tc for tc in test_cases if "R8" in tc["id"]]
    error_cases = [tc for tc in test_cases if "ERR" in tc["id"]]
    batch_cases = [tc for tc in test_cases if "BATCH" in tc["id"]]
    
    print(f"  - R7相关测试用例: {len(r7_cases)} 个")
    print(f"  - R8相关测试用例: {len(r8_cases)} 个")
    print(f"  - 错误处理测试用例: {len(error_cases)} 个")
    print(f"  - 批量查询测试用例: {len(batch_cases)} 个")
    
    print("\n3. 性能测试场景:")
    scenarios = generate_performance_scenarios()
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n场景{i}: {scenario['name']}")
        print(f"  并发用户: {scenario['concurrent_users']}")
        print(f"  持续时间: {scenario['duration_seconds']}秒")
        print(f"  预期平均响应时间: <{scenario['expected_avg_response_time']}ms")
        print(f"  预期成功率: >{scenario['expected_success_rate']}%")
    
    print("\n4. 测试数据文件:")
    print("已生成以下文件:")
    print("  - 用户身份接口测试用例.md - 完整测试用例文档")
    print("  - user_identity_test_model.py - PICT测试模型生成脚本")
    print("  - generate_test_data.py - 测试数据生成脚本")
    
    # 保存测试用例到文件
    with open("test_cases.json", "w", encoding="utf-8") as f:
        json.dump({
            "test_cases": test_cases,
            "performance_scenarios": scenarios,
            "generated_at": datetime.now().isoformat()
        }, f, indent=2, ensure_ascii=False)
    
    print("  - test_cases.json - 结构化测试用例数据")
    
    print("\n=== 使用说明 ===")
    print("1. 使用PICT模型生成组合测试用例:")
    print("   pict model.txt > pict_results.txt")
    print("2. 使用生成的测试用例进行API测试")
    print("3. 参考性能测试场景进行压力测试")
    print("4. 验证所有测试用例通过后，R7/R8身份功能可上线")

if __name__ == "__main__":
    main()