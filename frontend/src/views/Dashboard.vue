<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <!-- 当前黄金价格卡片 -->
      <el-col :span="6">
        <el-card shadow="hover" class="price-card">
          <div class="card-content">
            <div class="card-title">当前价格</div>
            <div class="card-value">
              ${{ currentPrice?.price.toFixed(2) || '0.00' }}
            </div>
            <div class="card-change" :class="priceChangeClass">
              <el-icon v-if="currentPrice?.change > 0"><TrendCharts /></el-icon>
              <el-icon v-else-if="currentPrice?.change < 0"><Bottom /></el-icon>
              <span>{{ currentPrice?.change_percent.toFixed(2) || '0.00' }}%</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 24小时最高价 -->
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="card-content">
            <div class="card-title">24小时最高</div>
            <div class="card-value">
              ${{ currentPrice?.high.toFixed(2) || '0.00' }}
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 24小时最低价 -->
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="card-content">
            <div class="card-title">24小时最低</div>
            <div class="card-value">
              ${{ currentPrice?.low.toFixed(2) || '0.00' }}
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 24小时成交量 -->
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="card-content">
            <div class="card-title">24小时成交量</div>
            <div class="card-value">
              {{ formatVolume(currentPrice?.volume || 0) }}
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <!-- 价格趋势图 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>价格趋势（7天）</span>
              <el-button size="small" @click="refreshData">刷新</el-button>
            </div>
          </template>
          <div v-loading="loading" class="chart-container" id="priceChart"></div>
        </el-card>
      </el-col>

      <!-- 最新新闻 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>最新新闻</span>
              <el-button size="small" link @click="$router.push('/news-analysis')">
                查看更多
              </el-button>
            </div>
          </template>
          <div v-loading="newsLoading">
            <div v-for="news in newsList" :key="news.id" class="news-item">
              <div class="news-title" @click="openNewsUrl(news.url)">
                {{ news.title }}
              </div>
              <div class="news-meta">
                <span>{{ news.source }}</span>
                <span>{{ formatDate(news.published_at) }}</span>
              </div>
            </div>
            <el-empty v-if="newsList.length === 0" description="暂无新闻" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <!-- 快捷操作 -->
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>快捷操作</span>
          </template>
          <el-row :gutter="10">
            <el-col :span="8">
              <el-button type="primary" plain @click="$router.push('/investment-advice')">
                <el-icon><ChatDotRound /></el-icon>
                获取投资建议
              </el-button>
            </el-col>
            <el-col :span="8">
              <el-button type="success" plain @click="$router.push('/history-analysis')">
                <el-icon><DataAnalysis /></el-icon>
                查看历史分析
              </el-button>
            </el-col>
            <el-col :span="8">
              <el-button type="warning" plain @click="$router.push('/chat')">
                <el-icon><ChatLineRound /></el-icon>
                咨询AI助手
              </el-button>
            </el-col>
          </el-row>
        </el-card>
      </el-col>

      <!-- 市场概览 -->
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>市场概览</span>
          </template>
          <el-row :gutter="10">
            <el-col :span="8">
              <div class="market-item">
                <div class="market-label">RSI</div>
                <div class="market-value">{{ indicators?.rsi?.toFixed(2) || '0.00' }}</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="market-item">
                <div class="market-label">MA5</div>
                <div class="market-value">
                  ${{ indicators?.ma?.ma5?.toFixed(2) || '0.00' }}
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="market-item">
                <div class="market-label">MA20</div>
                <div class="market-value">
                  ${{ indicators?.ma?.ma20?.toFixed(2) || '0.00' }}
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { goldPriceApi, newsApi } from '@/api'
import type { GoldPrice, PriceHistory, TechnicalIndicators } from '@/api/goldPrice'
import type { News } from '@/api/news'

const loading = ref(false)
const newsLoading = ref(false)
const currentPrice = ref<GoldPrice | null>(null)
const historyData = ref<PriceHistory[]>([])
const newsList = ref<News[]>([])
const indicators = ref<TechnicalIndicators | null>(null)
let priceChart: echarts.ECharts | null = null

const priceChangeClass = computed(() => {
  if (!currentPrice.value) return ''
  return currentPrice.value.change > 0 ? 'positive' : 'negative'
})

// 格式化成交量
const formatVolume = (volume: number) => {
  if (volume >= 1000000) {
    return (volume / 1000000).toFixed(2) + 'M'
  } else if (volume >= 1000) {
    return (volume / 1000).toFixed(2) + 'K'
  }
  return volume.toString()
}

// 格式化日期
const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60))

  if (diff < 1) return '刚刚'
  if (diff < 24) return `${diff}小时前`
  return `${Math.floor(diff / 24)}天前`
}

// 打开新闻链接
const openNewsUrl = (url: string) => {
  if (url) {
    window.open(url, '_blank')
  }
}

// 初始化图表
const initChart = () => {
  const chartDom = document.getElementById('priceChart')
  if (!chartDom) return

  priceChart = echarts.init(chartDom)
  updateChart()
}

// 更新图表
const updateChart = () => {
  if (!priceChart || !historyData.value.length) return

  const dates = historyData.value.map((item) => item.date)
  const prices = historyData.value.map((item) => item.close)

  const option = {
    tooltip: {
      trigger: 'axis',
    },
    xAxis: {
      type: 'category',
      data: dates,
    },
    yAxis: {
      type: 'value',
      scale: true,
    },
    series: [
      {
        name: '价格',
        type: 'line',
        data: prices,
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' },
          ]),
        },
      },
    ],
  }

  priceChart.setOption(option)
}

// 刷新数据
const refreshData = async () => {
  await fetchData()
}

// 获取数据
const fetchData = async () => {
  loading.value = true
  try {
    // 获取当前价格
    const priceRes = await goldPriceApi.getCurrentPrice('GC=F')
    currentPrice.value = priceRes.data

    // 获取历史数据（7天）
    const historyRes = await goldPriceApi.getHistoryPrices('GC=F', '5d')
    historyData.value = historyRes.data

    // 获取技术指标
    const indicatorsRes = await goldPriceApi.getTechnicalIndicators('GC=F', '5d')
    indicators.value = indicatorsRes.data

    // 更新图表
    await nextTick()
    updateChart()
  } catch (error) {
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 获取新闻
const fetchNews = async () => {
  newsLoading.value = true
  try {
    const res = await newsApi.getLatestNews(5)
    newsList.value = res.data
  } catch (error) {
    ElMessage.error('获取新闻失败')
  } finally {
    newsLoading.value = false
  }
}

onMounted(async () => {
  await fetchData()
  await fetchNews()
  await nextTick()
  initChart()

  window.addEventListener('resize', () => {
    priceChart?.resize()
  })
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.card-content {
  text-align: center;
}

.card-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.card-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 10px;
}

.card-change {
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
}

.card-change.positive {
  color: #67c23a;
}

.card-change.negative {
  color: #f56c6c;
}

.stat-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-card .card-title {
  color: #fff;
}

.stat-card .card-value {
  color: #fff;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-container {
  height: 300px;
}

.news-item {
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.news-item:last-child {
  border-bottom: none;
}

.news-title {
  font-size: 14px;
  color: #303133;
  cursor: pointer;
  margin-bottom: 5px;
  line-height: 1.4;
}

.news-title:hover {
  color: #409eff;
}

.news-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
}

.market-item {
  text-align: center;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}

.market-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 5px;
}

.market-value {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}
</style>