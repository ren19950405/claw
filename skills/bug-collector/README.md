# bug-collector

一键收集和记录 Bug 到飞书多维表格，并自动给 Bug 提出人增加表格编辑权限。

## 功能特性

- 🚀 **快速记录**：通过简单对话或命令行快速收集 Bug 信息
- 🏷️ **自动分类**：基于关键词自动分类 Bug（前端、后端、移动端等）
- 📊 **飞书集成**：无缝集成飞书多维表格（Bitable）
- 🔐 **权限管理**：自动给 Bug 提出人添加编辑权限
- 🔄 **状态跟踪**：支持 Bug 状态更新和生命周期管理
- 📝 **灵活配置**：支持自定义字段、分类规则和通知设置

## 安装和配置

### 1. 前置要求

- Python 3.7+
- 飞书开放平台应用（需要以下权限）：
  - `bitable:record:read`
  - `bitable:record:write`
  - `drive:drive:readonly`
  - `drive:drive:write`

### 2. 安装依赖

```bash
# 克隆或下载技能文件
cd ~/.openclaw/workspace/skills/bug-collector

# 安装 Python 依赖
pip install -r requirements.txt
```

### 3. 配置飞书应用

1. 登录 [飞书开放平台](https://open.feishu.cn/)
2. 创建企业自建应用
3. 添加上述权限
4. 获取 `app_id` 和 `app_secret`
5. 发布应用版本并申请权限

### 4. 配置技能

```bash
# 复制配置文件模板
cp config.yaml.example config.yaml

# 编辑配置文件
vim config.yaml
```

主要配置项：
```yaml
feishu:
  app_id: "你的应用ID"
  app_secret: "你的应用密钥"
  default_bitable_url: "你的多维表格URL"
```

## 使用方法

### 1. 交互式模式

```bash
# 运行交互式 Bug 收集
python bug-collector.py

# 或指定配置文件
python bug-collector.py --config config.yaml
```

交互式流程：
1. 输入 Bug 标题和详细描述
2. 输入提出人信息（邮箱或飞书用户ID）
3. 选择优先级
4. 确认记录到多维表格
5. 系统自动分类、生成 Bug ID、记录到表格并添加权限

### 2. 命令行模式

```bash
# 非交互式记录 Bug
python bug-collector.py --non-interactive \
  --title "登录页面按钮点击无效" \
  --description "在登录页面点击提交按钮没有任何响应，控制台没有错误信息" \
  --reporter "zhangsan@company.com" \
  --priority "高" \
  --bitable-url "https://example.feishu.cn/base/xxx?table=yyy"
```

### 3. 作为 OpenClaw 技能使用

在 OpenClaw 会话中，可以直接使用技能：

```
用户：记录一个 Bug
助手：请描述 Bug 的详细信息...

用户：登录页面无法提交表单
助手：正在收集 Bug 信息...
```

## 权限管理

### 自动权限分配

技能会自动给 Bug 提出人添加编辑权限，支持以下用户标识类型：
- **邮箱**：`user@example.com`
- **飞书 User ID**：`u_1234567890`
- **飞书 Open ID**：`ou_abcdefghij`
- **飞书 Union ID**：`on_xyz123456`

### 权限级别

- **查看权限**：只能查看表格内容
- **编辑权限**：可以编辑自己创建的记录（默认）
- **完全权限**：可以编辑所有记录

### 权限验证

权限添加成功后，用户会：
1. 在飞书多维表格的"协作成员"中看到自己的名字
2. 可以编辑自己提交的 Bug 记录
3. 可以查看其他 Bug 记录（根据权限设置）

## 表格设计建议

### 推荐字段结构

| 字段名 | 类型 | 说明 |
|--------|------|------|
| Bug ID | 文本 | 唯一标识符，自动生成 |
| 标题 | 文本 | Bug 简要描述 |
| 详细描述 | 文本 | 完整的问题描述 |
| 提出人 | 人员 | Bug 报告者 |
| 提出时间 | 日期时间 | 报告时间 |
| 分类 | 单选 | 自动分类结果 |
| 优先级 | 单选 | 高/中/低 |
| 状态 | 单选 | 新建/处理中/已解决/已关闭 |
| 负责人 | 人员 | Bug 处理人 |
| 解决时间 | 日期时间 | 解决时间 |
| 备注 | 文本 | 附加信息 |

### 扩展字段（可选）

- **复现步骤**：详细的重现步骤
- **预期结果**：期望的正常行为
- **实际结果**：实际观察到的行为
- **影响版本**：受影响的软件版本
- **截图链接**：问题截图
- **环境信息**：操作系统、浏览器等
- **相关任务**：关联的任务或 PR

## 自动分类规则

技能内置了基于关键词的自动分类：

| 分类 | 关键词示例 |
|------|------------|
| 前端 | UI, 界面, 样式, CSS, JavaScript, 浏览器 |
| 后端 | API, 服务器, 数据库, 性能, 接口 |
| 移动端 | iOS, Android, 手机, APP, 移动端 |
| 功能 | 功能, 特性, 需求, 业务逻辑, 流程 |
| 安全 | 安全, 漏洞, 权限, 认证, 加密 |
| 文档 | 文档, 说明, 帮助, 教程, 注释 |
| 其他 | 未匹配到以上分类的 Bug |

### 自定义分类规则

在 `config.yaml` 中修改 `categories` 配置：

```yaml
categories:
  前端:
    - "UI"
    - "界面"
    - "样式"
    - "CSS"
    - "JavaScript"
    - "浏览器"
    - "前端"
    - "网页"
  
  你的自定义分类:
    - "关键词1"
    - "关键词2"
    - "关键词3"
```

## 错误处理

### 常见错误及解决方案

1. **API 权限不足**
   ```
   错误：没有访问多维表格的权限
   解决方案：检查飞书应用的权限设置，确保有 bitable:record:write 权限
   ```

2. **用户标识无效**
   ```
   错误：无法识别用户标识 user@example.com
   解决方案：确认用户标识格式正确，或尝试使用飞书 User ID
   ```

3. **网络连接问题**
   ```
   错误：连接飞书 API 超时
   解决方案：检查网络连接，或增加 timeout 配置
   ```

4. **表格字段不匹配**
   ```
   错误：字段"Bug ID"在多维表格中不存在
   解决方案：检查表格字段配置，或使用 --update-fields 更新表格结构
   ```

### 调试模式

启用调试日志查看详细执行过程：

```bash
# 修改 config.yaml
logging:
  level: "DEBUG"

# 或通过环境变量
export BUG_COLLECTOR_LOG_LEVEL=DEBUG
python bug-collector.py
```

## 高级功能

### 批量导入

```bash
# 从 CSV 文件批量导入 Bug
python bug-collector.py --batch-import bugs.csv

# CSV 格式：
# title,description,reporter,priority,category
# "登录失败","用户无法登录","user@example.com","高","功能"
```

### 数据导出

```bash
# 导出多维表格中的 Bug 数据
python bug-collector.py --export --output bugs.json

# 导出指定时间范围的数据
python bug-collector.py --export --start-date 2024-01-01 --end-date 2024-01-31
```

### 权限审计

```bash
# 检查表格权限分配情况
python bug-collector.py --audit-permissions

# 清理无效权限
python bug-collector.py --cleanup-permissions --dry-run
```

### 统计报告

```bash
# 生成 Bug 统计报告
python bug-collector.py --stats --period month

# 输出示例：
# 本月 Bug 统计：
# - 总数: 42
# - 按分类: 前端(15), 后端(20), 移动端(7)
# - 按状态: 新建(10), 处理中(25), 已解决(7)
# - 按优先级: 高(5), 中(30), 低(7)
```

## 集成示例

### 与 CI/CD 集成

```yaml
# GitHub Actions 示例
name: Record Test Failures
on:
  workflow_run:
    workflows: ["Tests"]
    types:
      - completed

jobs:
  record-bugs:
    runs-on: ubuntu-latest
    if: ${{ github.event.workflow_run.conclusion == 'failure' }}
    steps:
      - uses: actions/checkout@v3
      
      - name: Record Bug
        run: |
          python bug-collector.py --non-interactive \
            --title "CI测试失败: ${{ github.event.workflow_run.name }}" \
            --description "测试运行失败，详情见: ${{ github.event.workflow_run.html_url }}" \
            --reporter "ci-bot@company.com" \
            --priority "高" \
            --bitable-url "${{ secrets.BITABLE_URL }}"
```

### 与监控系统集成

```python
# Prometheus Alertmanager webhook 示例
@app.route('/webhook/alert', methods=['POST'])
def handle_alert():
    alert_data = request.json
    
    for alert in alert_data.get('alerts', []):
        if alert['status'] == 'firing':
            # 记录为 Bug
            subprocess.run([
                'python', 'bug-collector.py', '--non-interactive',
                '--title', f"监控告警: {alert['labels']['alertname']}",
                '--description', alert['annotations']['description'],
                '--reporter', 'monitoring@company.com',
                '--priority', '高' if alert['labels']['severity'] == 'critical' else '中',
                '--bitable-url', os.environ['BITABLE_URL']
            ])
    
    return 'OK'
```

## 最佳实践

### 1. 权限管理
- 定期审计权限分配情况
- 清理离职员工的权限
- 使用最小权限原则

### 2. 数据质量
- 设置必填字段验证
- 定期清理重复或无效记录
- 建立 Bug 生命周期管理流程

### 3. 性能优化
- 批量处理大量记录
- 缓存频繁访问的数据
- 合理设置 API 调用频率

### 4. 安全性
- 保护配置文件中的敏感信息
- 使用环境变量存储密钥
- 定期更新依赖包

## 故障排除

### 查看日志
```bash
# 查看应用日志
tail -f logs/bug-collector.log

# 查看错误日志
tail -f logs/errors.log
```

### 测试连接
```bash
# 测试飞书 API 连接
python -c "from bug_collector import BugCollector; c = BugCollector(); print('连接测试通过')"
```

### 验证配置
```bash
# 验证配置文件
python bug-collector.py --validate-config
```

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 支持基本 Bug 记录功能
- 自动分类和权限管理
- 交互式和命令行模式

### v1.1.0 (计划中)
- 支持批量导入/导出
- 增强的错误处理和重试机制
- 更多的集成选项
- 性能优化

## 获取帮助

- 查看详细文档：`docs/` 目录
- 报告问题：[GitHub Issues](https://github.com/your-repo/bug-collector/issues)
- 联系维护者：team@example.com

## 许可证

MIT License