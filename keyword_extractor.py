#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
群消息关键词提取工具
支持多种提取算法
"""

import jieba
import jieba.analyse
from collections import Counter
import re
import json
from typing import List, Dict, Any

class KeywordExtractor:
    def __init__(self):
        """初始化关键词提取器"""
        # 加载停用词表
        self.stopwords = self.load_stopwords()
        
        # 初始化jieba
        jieba.initialize()
        
    def load_stopwords(self) -> set:
        """加载中文停用词表"""
        stopwords = set([
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你',
            '会', '着', '没有', '看', '好', '自己', '这', '那', '他', '她', '它', '我们', '你们', '他们', '什么', '怎么', '为什么', '吗',
            '呢', '吧', '啊', '哦', '嗯', '哈', '哈哈', '呵呵', '嘿嘿', '嘻嘻', '哈哈哈哈哈'
        ])
        return stopwords
    
    def extract_keywords_tfidf(self, text: str, top_k: int = 10) -> List[str]:
        """
        使用TF-IDF算法提取关键词
        Args:
            text: 输入文本
            top_k: 返回关键词数量
        Returns:
            关键词列表
        """
        # 使用jieba的TF-IDF提取
        keywords = jieba.analyse.extract_tags(
            text, 
            topK=top_k,
            withWeight=False,
            allowPOS=('n', 'nr', 'ns', 'nt', 'nz', 'v', 'vn')  # 名词和动词
        )
        return keywords
    
    def extract_keywords_textrank(self, text: str, top_k: int = 10) -> List[str]:
        """
        使用TextRank算法提取关键词
        Args:
            text: 输入文本
            top_k: 返回关键词数量
        Returns:
            关键词列表
        """
        # 使用jieba的TextRank提取
        keywords = jieba.analyse.textrank(
            text,
            topK=top_k,
            withWeight=False,
            allowPOS=('n', 'nr', 'ns', 'nt', 'nz', 'v', 'vn')
        )
        return keywords
    
    def extract_keywords_frequency(self, text: str, top_k: int = 10) -> List[str]:
        """
        基于词频统计提取关键词
        Args:
            text: 输入文本
            top_k: 返回关键词数量
        Returns:
            关键词列表
        """
        # 分词
        words = jieba.lcut(text)
        
        # 过滤停用词和短词
        filtered_words = [
            word for word in words 
            if len(word) > 1 and word not in self.stopwords and not re.match(r'^\d+$', word)
        ]
        
        # 统计词频
        word_counts = Counter(filtered_words)
        
        # 获取高频词
        keywords = [word for word, _ in word_counts.most_common(top_k)]
        
        return keywords
    
    def extract_from_messages(self, messages: List[str], method: str = 'tfidf', top_k: int = 10) -> Dict[str, Any]:
        """
        从多条消息中提取关键词
        Args:
            messages: 消息列表
            method: 提取方法 (tfidf/textrank/frequency)
            top_k: 每个消息的关键词数量
        Returns:
            关键词统计结果
        """
        all_keywords = []
        
        for message in messages:
            if not message or len(message.strip()) < 3:
                continue
                
            if method == 'tfidf':
                keywords = self.extract_keywords_tfidf(message, top_k)
            elif method == 'textrank':
                keywords = self.extract_keywords_textrank(message, top_k)
            else:  # frequency
                keywords = self.extract_keywords_frequency(message, top_k)
            
            all_keywords.extend(keywords)
        
        # 统计所有关键词
        keyword_counts = Counter(all_keywords)
        
        # 按频率排序
        sorted_keywords = keyword_counts.most_common()
        
        return {
            'total_messages': len(messages),
            'total_keywords': len(all_keywords),
            'unique_keywords': len(keyword_counts),
            'keywords': sorted_keywords,
            'top_keywords': sorted_keywords[:top_k]
        }
    
    def generate_wordcloud_data(self, messages: List[str], top_n: int = 30) -> Dict[str, int]:
        """
        生成词云数据
        Args:
            messages: 消息列表
            top_n: 词云显示的最大词数
        Returns:
            词频字典
        """
        result = self.extract_from_messages(messages, method='frequency', top_k=50)
        
        # 转换为词云格式
        wordcloud_data = {}
        for keyword, count in result['keywords'][:top_n]:
            wordcloud_data[keyword] = count
        
        return wordcloud_data
    
    def analyze_topic_trends(self, messages: List[str], time_groups: Dict[str, List[str]] = None) -> Dict[str, Any]:
        """
        分析话题趋势
        Args:
            messages: 消息列表
            time_groups: 按时间分组的消息
        Returns:
            话题趋势分析
        """
        if time_groups is None:
            # 如果没有时间分组，按消息顺序分组
            group_size = max(1, len(messages) // 3)
            time_groups = {
                'early': messages[:group_size],
                'middle': messages[group_size:2*group_size],
                'late': messages[2*group_size:]
            }
        
        trends = {}
        for period, period_messages in time_groups.items():
            if period_messages:
                result = self.extract_from_messages(period_messages, method='tfidf', top_k=5)
                trends[period] = {
                    'top_keywords': result['top_keywords'],
                    'message_count': len(period_messages)
                }
        
        return trends


def main():
    """示例使用"""
    extractor = KeywordExtractor()
    
    # 示例消息
    sample_messages = [
        "今天天气真好，我们去公园散步吧",
        "公园里有很多人在锻炼身体",
        "下午可能会下雨，记得带伞",
        "天气预报说今天有阵雨",
        "我们还是去室内活动比较好",
        "可以去图书馆或者咖啡馆",
        "咖啡馆的环境不错，适合聊天",
        "图书馆比较安静，可以看书学习"
    ]
    
    print("=== 关键词提取示例 ===")
    print(f"消息数量: {len(sample_messages)}")
    print()
    
    # 使用不同方法提取关键词
    methods = ['tfidf', 'textrank', 'frequency']
    for method in methods:
        print(f"使用 {method.upper()} 方法提取:")
        result = extractor.extract_from_messages(sample_messages, method=method, top_k=5)
        print(f"  总关键词数: {result['total_keywords']}")
        print(f"  唯一关键词: {result['unique_keywords']}")
        print(f"  前5关键词: {[kw for kw, _ in result['top_keywords']]}")
        print()
    
    # 生成词云数据
    print("=== 词云数据 ===")
    wordcloud_data = extractor.generate_wordcloud_data(sample_messages, top_n=10)
    for word, count in wordcloud_data.items():
        print(f"  {word}: {count}")
    print()
    
    # 话题趋势分析
    print("=== 话题趋势分析 ===")
    trends = extractor.analyze_topic_trends(sample_messages)
    for period, data in trends.items():
        print(f"  {period}阶段:")
        print(f"    消息数: {data['message_count']}")
        keywords = [kw for kw, _ in data['top_keywords']]
        print(f"    热门话题: {', '.join(keywords)}")


if __name__ == "__main__":
    main()