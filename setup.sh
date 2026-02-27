#!/bin/bash

# 群消息关键词提取系统安装脚本

set -e

echo "=== 群消息关键词提取系统安装 ==="
echo

# 检查Python版本
echo "检查Python版本..."
python3 --version || { echo "Python3未安装，请先安装Python3"; exit 1; }

# 创建虚拟环境
echo "创建虚拟环境..."
python3 -m venv venv || { echo "创建虚拟环境失败"; exit 1; }

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "安装依赖包..."
pip install --upgrade pip

# 安装主要依赖
pip install jieba flask sqlite3

# 安装可选依赖（用于高级功能）
echo "安装可选依赖..."
pip install pandas numpy matplotlib wordcloud || echo "可选依赖安装失败，基础功能仍可用"

# 创建必要的目录
echo "创建目录结构..."
mkdir -p templates
mkdir -p static
mkdir -p logs

# 检查文件是否存在
echo "检查必要文件..."
if [ ! -f "keyword_extractor.py" ]; then
    echo "错误: keyword_extractor.py 不存在"
    exit 1
fi

if [ ! -f "group_message_monitor.py" ]; then
    echo "错误: group_message_monitor.py 不存在"
    exit 1
fi

if [ ! -f "web_dashboard.py" ]; then
    echo "错误: web_dashboard.py 不存在"
    exit 1
fi

if [ ! -d "templates" ]; then
    echo "错误: templates 目录不存在"
    exit 1
fi

# 测试基本功能
echo "测试基本功能..."
python3 -c "import jieba; import flask; print('依赖检查通过')" || { echo "依赖检查失败"; exit 1; }

# 初始化数据库
echo "初始化数据库..."
python3 -c "
from group_message_monitor import GroupMessageDatabase
db = GroupMessageDatabase()
print('数据库初始化完成')
"

# 创建启动脚本
echo "创建启动脚本..."
cat > start.sh << 'EOF'
#!/bin/bash

# 启动群消息关键词提取系统

set -e

# 激活虚拟环境
source venv/bin/activate

echo "=== 启动群消息关键词提取系统 ==="
echo

# 检查端口是否被占用
PORT=5000
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null ; then
    echo "端口 $PORT 已被占用，尝试使用其他端口..."
    PORT=5001
fi

# 启动Web仪表板
echo "启动Web仪表板 (端口: $PORT)..."
python3 web_dashboard.py &

WEB_PID=$!
echo "Web仪表板进程ID: $WEB_PID"

# 创建监控器示例
echo "创建示例监控器..."
python3 -c "
from group_message_monitor import GroupMessageMonitor
import time
from datetime import datetime

# 创建测试监控器
monitor = GroupMessageMonitor('test_group_001')
monitor.start_monitoring()

# 添加一些测试消息
test_messages = [
    {
        'message_id': 'test_msg_001',
        'group_id': 'test_group_001',
        'sender_id': 'user_001',
        'sender_name': '测试用户1',
        'content': '大家好，今天我们来讨论一下人工智能的发展',
        'timestamp': datetime.now().isoformat()
    },
    {
        'message_id': 'test_msg_002',
        'group_id': 'test_group_001',
        'sender_id': 'user_002',
        'sender_name': '测试用户2',
        'content': '人工智能在医疗领域的应用越来越广泛',
        'timestamp': datetime.now().isoformat()
    },
    {
        'message_id': 'test_msg_003',
        'group_id': 'test_group_001',
        'sender_id': 'user_003',
        'sender_name': '测试用户3',
        'content': '机器学习算法需要大量的数据训练',
        'timestamp': datetime.now().isoformat()
    },
    {
        'message_id': 'test_msg_004',
        'group_id': 'test_group_001',
        'sender_id': 'user_001',
        'sender_name': '测试用户1',
        'content': '深度学习在图像识别方面表现突出',
        'timestamp': datetime.now().isoformat()
    },
    {
        'message_id': 'test_msg_005',
        'group_id': 'test_group_001',
        'sender_id': 'user_002',
        'sender_name': '测试用户2',
        'content': '自然语言处理技术让机器能理解人类语言',
        'timestamp': datetime.now().isoformat()
    }
]

for msg in test_messages:
    monitor.add_message(msg)
    time.sleep(0.5)

print('测试数据已添加')
print('监控器运行中...')

# 保持运行
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    monitor.stop_monitoring()
    print('监控器已停止')
" &

MONITOR_PID=$!
echo "监控器进程ID: $MONITOR_PID"

echo
echo "=== 系统启动完成 ==="
echo "Web仪表板: http://localhost:$PORT"
echo "测试群组ID: test_group_001"
echo
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
wait

# 清理
kill $WEB_PID 2>/dev/null || true
kill $MONITOR_PID 2>/dev/null || true
echo "所有服务已停止"
EOF

chmod +x start.sh

# 创建停止脚本
echo "创建停止脚本..."
cat > stop.sh << 'EOF'
#!/bin/bash

# 停止群消息关键词提取系统

echo "停止所有相关进程..."

# 停止Web仪表板
pkill -f "python3 web_dashboard.py" 2>/dev/null || true

# 停止监控器
pkill -f "group_message_monitor" 2>/dev/null || true

echo "系统已停止"
EOF

chmod +x stop.sh

# 创建配置文件
echo "创建配置文件..."
cat > config.yaml << 'EOF'
# 群消息关键词提取系统配置

database:
  path: "group_messages.db"
  backup_dir: "backups"
  backup_interval: 86400  # 24小时备份一次

monitoring:
  default_group: "test_group_001"
  realtime_update_interval: 300  # 5分钟更新一次实时数据
  max_message_queue: 1000

extraction:
  methods:
    - "tfidf"
    - "textrank"
    - "frequency"
  default_method: "tfidf"
  top_k_keywords: 10
  stopwords_file: "stopwords.txt"

web:
  host: "0.0.0.0"
  port: 5000
  debug: false
  secret_key: "change_this_to_a_random_secret_key"

logging:
  level: "INFO"
  file: "logs/system.log"
  max_size_mb: 10
  backup_count: 5

# 集成配置（可选）
integrations:
  feishu:
    enabled: false
    app_id: ""
    app_secret: ""
  
  wechat:
    enabled: false
    app_id: ""
    app_secret: ""
EOF

# 创建使用说明
echo "创建使用说明..."
cat > README.md << 'EOF'
# 群消息关键词提取系统

## 功能特性

1. **实时监控** - 实时提取群消息关键词
2. **多算法支持** - TF-IDF、TextRank、词频统计
3. **可视化分析** - Web仪表板展示数据
4. **趋势分析** - 消息趋势、时段分布
5. **词云生成** - 可视化关键词热度
6. **搜索功能** - 全文搜索历史消息

## 快速开始

### 1. 安装
```bash
# 运行安装脚本
chmod +x setup.sh
./setup.sh
```

### 2. 启动
```bash
# 启动系统
./start.sh
```

### 3. 访问
打开浏览器访问：http://localhost:5000

### 4. 停止
```bash
# 停止系统
./stop.sh
```

## 系统架构

```
├── keyword_extractor.py     # 关键词提取核心算法
├── group_message_monitor.py # 消息监控与数据库管理
├── web_dashboard.py        # Web界面服务器
├── templates/              # HTML模板
├── venv/                  # Python虚拟环境
└── group_messages.db      # SQLite数据库
```

## API接口

### 实时数据
- `GET /api/realtime` - 获取实时监控数据

### 群组管理
- `GET /api/groups` - 获取所有群组列表
- `GET /api/group/<group_id>` - 获取群组详情

### 分析功能
- `POST /api/analyze` - 分析文本关键词
- `GET /api/trends/<group_id>` - 获取趋势数据
- `GET /api/wordcloud/<group_id>` - 获取词云数据

### 搜索功能
- `GET /api/search` - 搜索历史消息

## 配置说明

编辑 `config.yaml` 文件修改系统配置：

```yaml
database:
  path: "group_messages.db"  # 数据库文件路径

web:
  host: "0.0.0.0"           # 监听地址
  port: 5000                # 监听端口

extraction:
  default_method: "tfidf"   # 默认提取算法
  top_k_keywords: 10        # 提取关键词数量
```

## 集成指南

### 集成飞书
1. 在飞书开放平台创建应用
2. 获取 App ID 和 App Secret
3. 在 `config.yaml` 中配置：
```yaml
integrations:
  feishu:
    enabled: true
    app_id: "your_app_id"
    app_secret: "your_app_secret"
```

### 集成微信
1. 在微信开放平台创建应用
2. 获取 App ID 和 App Secret
3. 在 `config.yaml` 中配置：
```yaml
integrations:
  wechat:
    enabled: true
    app_id: "your_app_id"
    app_secret: "your_app_secret"
```

## 高级功能

### 自定义停用词
创建 `stopwords.txt` 文件，每行一个停用词：
```
的
了
在
是
我
```

### 数据备份
系统自动备份数据库到 `backups/` 目录，可通过配置修改备份间隔。

### 性能优化
- 调整 `max_message_queue` 控制内存使用
- 修改 `realtime_update_interval` 调整实时性
- 使用数据库索引优化查询性能

## 故障排除

### 常见问题

1. **端口被占用**
   ```bash
   # 修改 config.yaml 中的端口号
   port: 5001
   ```

2. **依赖安装失败**
   ```bash
   # 手动安装依赖
   pip install -r requirements.txt
   ```

3. **数据库错误**
   ```bash
   # 备份后删除数据库文件重新初始化
   mv group_messages.db group_messages.db.backup
   ```

### 日志查看
```bash
tail -f logs/system.log
```

## 开发指南

### 添加新算法
1. 在 `keyword_extractor.py` 中添加新方法
2. 在配置文件中注册算法
3. 更新Web界面支持新算法

### 扩展数据源
1. 创建新的消息适配器
2. 实现消息接收接口
3. 集成到监控器中

## 许可证

MIT License

## 支持与贡献

如有问题或建议，请提交 Issue 或 Pull Request。
```

echo
echo "=== 安装完成 ==="
echo
echo "下一步："
echo "1. 启动系统: ./start.sh"
echo "2. 访问: http://localhost:5000"
echo "3. 查看文档: cat README.md"
echo
echo "系统文件结构："
ls -la
echo
echo "祝您使用愉快！"