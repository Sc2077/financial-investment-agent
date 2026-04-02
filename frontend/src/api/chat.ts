import apiClient from './index'

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

export interface Conversation {
  id: string
  user_id: string
  title: string
  created_at: string
  updated_at: string
}

export const chatApi = {
  // 获取对话列表
  getConversations() {
    return apiClient.get<Conversation[]>('/api/conversations')
  },

  // 创建对话
  createConversation(title: string) {
    return apiClient.post<Conversation>('/api/conversations', { title })
  },

  // 获取对话详情
  getConversation(conversationId: string) {
    return apiClient.get<Conversation & { messages: Message[] }>(
      `/api/conversations/${conversationId}`
    )
  },

  // 删除对话
  deleteConversation(conversationId: string) {
    return apiClient.delete(`/api/conversations/${conversationId}`)
  },

  // 发送消息（流式）
  async sendMessage(
    conversationId: string,
    message: string,
    onChunk: (chunk: string) => void
  ) {
    const response = await fetch(
      `${apiClient.defaults.baseURL}/api/conversations/${conversationId}/chat`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify({ question: message }),
      }
    )

    if (!response.ok) {
      throw new Error('Failed to send message')
    }

    const reader = response.body?.getReader()
    const decoder = new TextDecoder()

    if (reader) {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6).trim()
            if (!dataStr || dataStr === '[DONE]') continue
            try {
              const data = JSON.parse(dataStr)
              if (data.chunk) {
                onChunk(data.chunk)
              }
            } catch (e) {
              console.error('Failed to parse SSE data:', dataStr, e)
            }
          }
        }
      }
    }
  },
}