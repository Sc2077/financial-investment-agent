import apiClient from './index'

export interface News {
  id: string
  title: string
  url: string
  source: string
  published_at: string
  content: string
  sentiment: 'positive' | 'negative' | 'neutral'
}

export interface NewsAnalysis {
  overall_sentiment: 'positive' | 'negative' | 'neutral'
  impact: 'positive' | 'negative' | 'neutral'
  key_points: string[]
  price_impact: string
}

export const newsApi = {
  // 获取最新新闻
  getLatestNews(limit: number = 10) {
    return apiClient.get<News[]>(`/api/news/latest?limit=${limit}`)
  },

  // 搜索新闻
  searchNews(keyword: string, limit: number = 10) {
    return apiClient.get<News[]>(`/api/news/search?keyword=${keyword}&limit=${limit}`)
  },

  // 分析新闻影响
  analyzeNews(newsIds?: string[]) {
    return apiClient.post<NewsAnalysis>('/api/news/analyze', newsIds)
  },

  // 根据情感获取新闻
  getNewsBySentiment(sentiment: string, days: number = 7, limit: number = 20) {
    return apiClient.get<News[]>(
      `/api/news/sentiment/${sentiment}?days=${days}&limit=${limit}`
    )
  },

  // 分析新闻文本
  analyzeNewsText(text: string) {
    return apiClient.post<{ sentiment: string; confidence: number }>(
      '/api/news/analyze-text',
      { text }
    )
  },
}