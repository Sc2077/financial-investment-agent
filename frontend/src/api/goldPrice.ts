import apiClient from './index'

export interface GoldPrice {
  symbol: string
  price: number
  change: number
  change_percent: number
  open: number
  high: number
  low: number
  volume: number
  timestamp: string
  currency: string
}

export interface PriceHistory {
  date: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface PriceStatistics {
  symbol: string
  highest: number
  lowest: number
  average: number
  volatility: number
  period: string
}

export interface TechnicalIndicators {
  symbol: string
  ma: {
    ma5: number
    ma10: number
    ma20: number
    ma50: number
  }
  rsi: number
  macd: {
    macd: number
    signal: number
    histogram: number
  }
}

export const goldPriceApi = {
  // 获取当前价格
  getCurrentPrice(symbol: string = 'GC=F') {
    return apiClient.get<GoldPrice>(`/api/gold-price/current?symbol=${symbol}`)
  },

  // 获取历史价格
  getHistoryPrices(symbol: string, period: string = '1y') {
    return apiClient.get<PriceHistory[]>(
      `/api/gold-price/history?symbol=${symbol}&period=${period}`
    )
  },

  // 获取价格统计
  getPriceStatistics(symbol: string, period: string = '1y') {
    return apiClient.get<PriceStatistics>(
      `/api/gold-price/statistics?symbol=${symbol}&period=${period}`
    )
  },

  // 获取技术指标
  getTechnicalIndicators(symbol: string, period: string = '1y') {
    return apiClient.get<TechnicalIndicators>(
      `/api/gold-price/indicators?symbol=${symbol}&period=${period}`
    )
  },

  // 获取可用品种
  getSymbols() {
    return apiClient.get<
      Array<{
        symbol: string
        name: string
        description: string
      }>
    >('/api/gold-price/symbols')
  },
}