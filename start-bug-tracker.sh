#!/bin/bash
# 启动Bug跟踪系统

echo "🚀 启动国际酒店Bug跟踪系统..."
echo ""

# 检查文件是否存在
if [ ! -f "bug-tracker.html" ]; then
    echo "❌ 错误: bug-tracker.html 文件不存在"
    exit 1
fi

# 获取当前目录
CURRENT_DIR=$(pwd)
HTML_FILE="$CURRENT_DIR/bug-tracker.html"

echo "📁 文件位置: $HTML_FILE"
echo "🌐 可以通过以下方式访问:"
echo ""
echo "1. 📱 直接在浏览器中打开文件:"
echo "   file://$HTML_FILE"
echo ""
echo "2. 🖥️  使用Python启动本地服务器:"
echo "   python3 -m http.server 8080"
echo "   然后在浏览器中访问: http://localhost:8080/bug-tracker.html"
echo ""
echo "3. 📋 复制到剪贴板 (macOS):"
echo "   echo 'file://$HTML_FILE' | pbcopy"
echo ""
echo "4. 🔗 生成可分享链接 (如果部署到服务器):"
echo "   # 需要将文件上传到Web服务器"
echo ""

# 尝试在默认浏览器中打开
if command -v xdg-open &> /dev/null; then
    # Linux
    echo "🖥️  正在在默认浏览器中打开..."
    xdg-open "file://$HTML_FILE" 2>/dev/null &
elif command -v open &> /dev/null; then
    # macOS
    echo "🍎 正在在默认浏览器中打开..."
    open "file://$HTML_FILE" 2>/dev/null &
else
    echo "⚠️  无法自动打开浏览器，请手动打开文件"
fi

echo ""
echo "📊 Bug统计:"
echo "   总Bug数: 5"
echo "   待处理: 5"
echo "   高优先级: 3"
echo "   最后更新: 2026-02-26 10:50 UTC"
echo ""
echo "💡 提示: 使用 '一键bug: [描述]' 命令添加新Bug"
echo "      使用 '查看bug列表' 命令查看所有Bug"