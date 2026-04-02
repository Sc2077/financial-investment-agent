import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/',
      component: () => import('@/views/Layout.vue'),
      redirect: '/dashboard',
      meta: { requiresAuth: true },
      children: [
        {
          path: '/dashboard',
          name: 'Dashboard',
          component: () => import('@/views/Dashboard.vue'),
          meta: { title: '仪表盘' },
        },
        {
          path: '/gold-price',
          name: 'GoldPrice',
          component: () => import('@/views/GoldPrice.vue'),
          meta: { title: '黄金价格' },
        },
        {
          path: '/history-analysis',
          name: 'HistoryAnalysis',
          component: () => import('@/views/HistoryAnalysis.vue'),
          meta: { title: '历史分析' },
        },
        {
          path: '/investment-advice',
          name: 'InvestmentAdvice',
          component: () => import('@/views/InvestmentAdvice.vue'),
          meta: { title: '投资建议' },
        },
        {
          path: '/news-analysis',
          name: 'NewsAnalysis',
          component: () => import('@/views/NewsAnalysis.vue'),
          meta: { title: '新闻分析' },
        },
        {
          path: '/chat',
          name: 'Chat',
          component: () => import('@/views/Chat.vue'),
          meta: { title: 'AI助手' },
        },
      ],
    },
  ],
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()

  if (to.meta.requiresAuth && !userStore.isAuthenticated) {
    next('/login')
  } else if (to.path === '/login' && userStore.isAuthenticated) {
    next('/')
  } else {
    next()
  }
})

export default router