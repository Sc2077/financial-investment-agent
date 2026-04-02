import apiClient from './index'

export interface MarketAnalysis {
  symbol: string
  timeframe: string
  trend: 'bullish' | 'bearish' | 'neutral'
  trend_description: string
  support_level: number
  resistance_level: number
  current_price: number
  indicators: {
    ma: Record<string, number>
    rsi: number
    macd: Record<string, number>
  }
  statistics: {
    highest: number
    lowest: number
    average: number
    volatility: number
  }
  analysis_summary: string
}

export interface InvestmentRecommendation {
  id: string
  symbol: string
  type: 'buy' | 'sell' | 'hold'
  target_price: number
  risk_level: string
  reason: string
  confidence: number
}

export interface InvestmentRecommendationResponse {
  id: string
  user_id: string
  symbol: string
  recommendation_type: 'buy' | 'sell' | 'hold'
  target_price: number
  risk_level: string
  reason: string
  created_at: string
}

export const investmentApi = {
  // 执行市场分析
  analyzeMarket(symbol: string, timeframe: string = '1m') {
    return apiClient.post<MarketAnalysis>('/api/investment/analyze', {
      symbol,
      timeframe,
    })
  },

  // 生成投资建议
  generateRecommendation(symbol: string, risk_level: string = 'moderate') {
    return apiClient.post<InvestmentRecommendation>(
      '/api/investment/recommendations',
      {
        symbol,
        risk_level,
      }
    )
  },

  // 获取投资建议列表
  getRecommendations(symbol?: string, skip: number = 0, limit: number = 100) {
    const params: any = { skip, limit }
    if (symbol) params.symbol = symbol
    return apiClient.get<InvestmentRecommendationResponse[]>(
      '/api/investment/recommendations',
      { params }
    )
  },

  // 获取投资建议详情
  getRecommendation(recommendationId: string) {
    return apiClient.get<InvestmentRecommendationResponse>(
      `/api/investment/recommendations/${recommendationId}`
    )
  },
}