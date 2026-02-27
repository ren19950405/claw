#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
关键词提取Web仪表板
提供可视化界面
"""

from flask import Flask, render_template, jsonify, request
import json
import sqlite3
from datetime import datetime, timedelta
from keyword_extractor import KeywordExtractor
from group_message_monitor import GroupMessageDatabase
import threading

app = Flask(__name__)
extractor = KeywordExtractor()
db = GroupMessageDatabase()

# 全局变量存储实时数据
realtime_data = {
    'last_update': None,
    'keyword_counts': {},
    'active_groups': set()
}

def update_realtime_data():
    """更新实时数据（后台线程）"""
    global realtime_data
    
    while True:
        try:
            # 获取所有群组
            conn = sqlite3.connect(db.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT DISTINCT group_id FROM messages')
            groups = [row[0] for row in cursor.fetchall()]
            
            # 更新每个群组的数据
            keyword_counts = {}
            for group_id in groups:
                keywords = db.get_top_keywords(group_id, days=1, limit=20)
                for item in keywords:
                    keyword = item['keyword']
                    count = item['count']
                    if keyword not in keyword_counts:
                        keyword_counts[keyword] = 0
                    keyword_counts[keyword] += count
            
            # 更新全局数据
            realtime_data['keyword_counts'] = dict(
                sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:50]
            )
            realtime_data['active_groups'] = set(groups)
            realtime_data['last_update'] = datetime.now().isoformat()
            
            conn.close()
            
        except Exception as e:
            print(f"更新实时数据失败: {e}")
        
        # 每5分钟更新一次
        threading.Event().wait(300)

# 启动后台更新线程
update_thread = threading.Thread(target=update_realtime_data, daemon=True)
update_thread.start()


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/realtime')
def get_realtime():
    """获取实时数据"""
    return jsonify({
        'status': 'success',
        'last_update': realtime_data['last_update'],
        'active_groups': len(realtime_data['active_groups']),
        'top_keywords': [
            {'keyword': k, 'count': v}
            for k, v in list(realtime_data['keyword_counts'].items())[:20]
        ]
    })


@app.route('/api/groups')
def get_groups():
    """获取所有群组"""
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT group_id, COUNT(*) as message_count, 
               MAX(timestamp) as last_activity
        FROM messages 
        GROUP BY group_id
        ORDER BY last_activity DESC
    ''')
    
    groups = []
    for row in cursor.fetchall():
        groups.append({
            'group_id': row[0],
            'message_count': row[1],
            'last_activity': row[2]
        })
    
    conn.close()
    
    return jsonify({
        'status': 'success',
        'groups': groups
    })


@app.route('/api/group/<group_id>')
def get_group_details(group_id):
    """获取群组详情"""
    # 基本信息
    stats = db.get_message_statistics(group_id, days=7)
    
    # 热门关键词
    top_keywords = db.get_top_keywords(group_id, days=7, limit=20)
    
    # 最近消息
    recent_messages = db.get_recent_messages(group_id, hours=24, limit=50)
    
    # 活跃用户
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT sender_name, COUNT(*) as message_count
        FROM messages 
        WHERE group_id = ? AND timestamp >= ?
        GROUP BY sender_name
        ORDER BY message_count DESC
        LIMIT 10
    ''', (group_id, (datetime.now() - timedelta(days=7)).isoformat()))
    
    active_users = []
    for row in cursor.fetchall():
        active_users.append({
            'name': row[0],
            'count': row[1]
        })
    
    conn.close()
    
    return jsonify({
        'status': 'success',
        'group_id': group_id,
        'statistics': stats,
        'top_keywords': top_keywords,
        'active_users': active_users,
        'recent_messages': recent_messages[:10]  # 只返回前10条
    })


@app.route('/api/analyze', methods=['POST'])
def analyze_text():
    """分析文本"""
    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({
            'status': 'error',
            'message': '请输入文本'
        })
    
    # 使用不同方法提取关键词
    methods = {
        'tfidf': extractor.extract_keywords_tfidf(text, top_k=10),
        'textrank': extractor.extract_keywords_textrank(text, top_k=10),
        'frequency': extractor.extract_keywords_frequency(text, top_k=10)
    }
    
    # 词频统计
    words = extractor.extract_keywords_frequency(text, top_k=50)
    word_counts = {}
    for word in words:
        word_counts[word] = word_counts.get(word, 0) + 1
    
    return jsonify({
        'status': 'success',
        'text_length': len(text),
        'methods': methods,
        'word_frequency': dict(sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:20])
    })


@app.route('/api/trends/<group_id>')
def get_trends(group_id):
    """获取趋势数据"""
    # 获取最近7天的数据
    trends_data = []
    
    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        
        conn = sqlite3.connect(db.db_path)
        cursor = conn.cursor()
        
        # 当天消息数
        start_time = f"{date} 00:00:00"
        end_time = f"{date} 23:59:59"
        
        cursor.execute('''
            SELECT COUNT(*) FROM messages 
            WHERE group_id = ? AND timestamp BETWEEN ? AND ?
        ''', (group_id, start_time, end_time))
        
        message_count = cursor.fetchone()[0]
        
        # 当天关键词
        if message_count > 0:
            cursor.execute('''
                SELECT m.content FROM messages m
                WHERE m.group_id = ? AND m.timestamp BETWEEN ? AND ?
            ''', (group_id, start_time, end_time))
            
            contents = [row[0] for row in cursor.fetchall() if row[0]]
            if contents:
                keywords = extractor.extract_from_messages(contents, method='tfidf', top_k=5)
                top_keywords = [kw for kw, _ in keywords['top_keywords']]
            else:
                top_keywords = []
        else:
            top_keywords = []
        
        conn.close()
        
        trends_data.append({
            'date': date,
            'message_count': message_count,
            'top_keywords': top_keywords
        })
    
    return jsonify({
        'status': 'success',
        'group_id': group_id,
        'trends': list(reversed(trends_data))  # 从旧到新排序
    })


@app.route('/api/wordcloud/<group_id>')
def get_wordcloud(group_id):
    """获取词云数据"""
    # 获取最近消息
    messages = db.get_recent_messages(group_id, hours=24, limit=200)
    contents = [msg['content'] for msg in messages if msg.get('content')]
    
    if not contents:
        return jsonify({
            'status': 'error',
            'message': '没有足够的数据生成词云'
        })
    
    # 生成词云数据
    wordcloud_data = extractor.generate_wordcloud_data(contents, top_n=50)
    
    # 转换为前端需要的格式
    wordcloud_formatted = [
        {'text': word, 'value': count}
        for word, count in wordcloud_data.items()
    ]
    
    return jsonify({
        'status': 'success',
        'group_id': group_id,
        'total_words': len(wordcloud_data),
        'wordcloud': wordcloud_formatted
    })


@app.route('/api/search')
def search_messages():
    """搜索消息"""
    query = request.args.get('q', '')
    group_id = request.args.get('group_id', '')
    
    if not query:
        return jsonify({
            'status': 'error',
            'message': '请输入搜索关键词'
        })
    
    conn = sqlite3.connect(db.db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if group_id:
        cursor.execute('''
            SELECT * FROM messages 
            WHERE group_id = ? AND content LIKE ?
            ORDER BY timestamp DESC
            LIMIT 50
        ''', (group_id, f'%{query}%'))
    else:
        cursor.execute('''
            SELECT * FROM messages 
            WHERE content LIKE ?
            ORDER BY timestamp DESC
            LIMIT 50
        ''', (f'%{query}%',))
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify({
        'status': 'success',
        'query': query,
        'count': len(results),
        'results': results
    })


if __name__ == '__main__':
    print("启动关键词提取Web仪表板...")
    print("访问 http://localhost:5000 查看界面")
    print("API接口:")
    print("  /api/realtime - 实时数据")
    print("  /api/groups - 群组列表")
    print("  /api/group/<group_id> - 群组详情")
    print("  /api/analyze - 文本分析")
    print("  /api/trends/<group_id> - 趋势分析")
    print("  /api/wordcloud/<group_id> - 词云数据")
    print("  /api/search - 消息搜索")
    
    app.run(debug=True, host='0.0.0.0', port=5000)