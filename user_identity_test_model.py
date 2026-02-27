#!/usr/bin/env python3
"""
用户身份接口测试用例设计
新增返回R7、R8身份
"""

# 定义参数和值
parameters = {
    # 用户身份类型 - 假设有多个身份类型，包括新增的R7和R8
    "身份类型": ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "管理员", "访客"],
    
    # 用户状态
    "用户状态": ["激活", "禁用", "锁定", "未验证"],
    
    # 请求方式
    "请求方式": ["GET", "POST", "PUT", "DELETE"],
    
    # 认证状态
    "认证状态": ["已认证", "未认证", "令牌过期", "令牌无效"],
    
    # 权限级别
    "权限级别": ["只读", "读写", "管理", "无权限"],
    
    # 接口版本
    "接口版本": ["v1", "v2", "v3", "最新"],
    
    # 返回格式
    "返回格式": ["JSON", "XML", "YAML", "纯文本"]
}

# 定义约束条件
constraints = [
    # 业务规则约束
    'IF [身份类型] = "访客" THEN [权限级别] = "只读"',
    'IF [用户状态] = "禁用" THEN [权限级别] = "无权限"',
    'IF [用户状态] = "未验证" THEN [认证状态] <> "已认证"',
    
    # 接口特定约束
    'IF [请求方式] = "DELETE" THEN [身份类型] IN {"管理员", "R8"}',  # 假设只有管理员和R8可以删除
    'IF [请求方式] = "PUT" THEN [权限级别] IN {"读写", "管理"}',
    
    # R7和R8特定权限（根据需求调整）
    'IF [身份类型] = "R7" THEN [权限级别] IN {"读写", "管理"}',
    'IF [身份类型] = "R8" THEN [权限级别] = "管理"',
    
    # 认证相关约束
    'IF [认证状态] = "未认证" THEN [权限级别] = "无权限"',
    'IF [认证状态] = "令牌过期" THEN [用户状态] <> "激活"',
    'IF [认证状态] = "令牌无效" THEN [用户状态] = "锁定"',
]

# 生成PICT模型
def generate_pict_model():
    model_lines = []
    
    # 添加注释
    model_lines.append("# 用户身份接口测试模型")
    model_lines.append("# 新增返回R7、R8身份")
    model_lines.append("")
    
    # 添加参数定义
    model_lines.append("# 参数定义")
    for param_name, values in parameters.items():
        values_str = ", ".join(f'"{v}"' for v in values)
        model_lines.append(f"{param_name}: {values_str}")
    
    model_lines.append("")
    model_lines.append("# 约束条件")
    for constraint in constraints:
        if not constraint.endswith(';'):
            constraint += ';'
        model_lines.append(constraint)
    
    return "\n".join(model_lines)

# 定义预期输出
def get_expected_output(test_case):
    """
    根据测试用例生成预期输出
    """
    identity = test_case.get("身份类型", "")
    user_status = test_case.get("用户状态", "")
    auth_status = test_case.get("认证状态", "")
    permission = test_case.get("权限级别", "")
    request_method = test_case.get("请求方式", "")
    
    # 基础验证
    if auth_status in ["未认证", "令牌无效"]:
        return "HTTP 401: 未认证"
    
    if user_status in ["禁用", "锁定"]:
        return "HTTP 403: 用户状态异常"
    
    # R7和R8身份验证
    if identity in ["R7", "R8"]:
        # 验证新增身份是否正确返回
        if permission == "无权限":
            return "HTTP 403: 权限不足"
        elif request_method == "DELETE" and identity != "R8" and identity != "管理员":
            return "HTTP 403: 无删除权限"
        else:
            return f"HTTP 200: 成功返回{identity}身份信息"
    
    # 其他身份
    if permission == "无权限":
        return "HTTP 403: 权限不足"
    
    # 成功情况
    return f"HTTP 200: 成功返回{identity}身份信息"

if __name__ == "__main__":
    # 生成PICT模型
    model = generate_pict_model()
    print("=== PICT模型 ===")
    print(model)
    
    print("\n=== 使用说明 ===")
    print("1. 将上述模型保存为 model.txt")
    print("2. 使用PICT工具生成测试用例:")
    print("   pict model.txt > test_cases.txt")
    print("3. 或使用在线PICT工具: https://pairwise.yuuniworks.com/")
    
    # 示例测试用例
    print("\n=== 示例测试用例 ===")
    sample_cases = [
        {"身份类型": "R7", "用户状态": "激活", "认证状态": "已认证", "权限级别": "读写", "请求方式": "GET", "接口版本": "v2", "返回格式": "JSON"},
        {"身份类型": "R8", "用户状态": "激活", "认证状态": "已认证", "权限级别": "管理", "请求方式": "DELETE", "接口版本": "最新", "返回格式": "JSON"},
        {"身份类型": "R1", "用户状态": "禁用", "认证状态": "已认证", "权限级别": "无权限", "请求方式": "GET", "接口版本": "v1", "返回格式": "JSON"},
        {"身份类型": "访客", "用户状态": "激活", "认证状态": "未认证", "权限级别": "只读", "请求方式": "GET", "接口版本": "v1", "返回格式": "纯文本"},
    ]
    
    for i, case in enumerate(sample_cases, 1):
        expected = get_expected_output(case)
        print(f"\n测试用例 {i}:")
        print(f"  身份类型: {case['身份类型']}")
        print(f"  用户状态: {case['用户状态']}")
        print(f"  认证状态: {case['认证状态']}")
        print(f"  权限级别: {case['权限级别']}")
        print(f"  请求方式: {case['请求方式']}")
        print(f"  接口版本: {case['接口版本']}")
        print(f"  返回格式: {case['返回格式']}")
        print(f"  预期输出: {expected}")