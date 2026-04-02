<template>
  <div class="chat-container">
    <el-card shadow="never" class="chat-card">
      <!-- 对话选择 -->
      <div class="chat-header">
        <el-select
          v-model="currentConversationId"
          placeholder="选择或创建对话"
          @change="handleConversationChange"
          style="width: 300px; margin-right: 10px"
        >
          <el-option
            v-for="conv in conversations"
            :key="conv.id"
            :label="conv.title"
            :value="conv.id"
          />
          <template #footer>
            <el-button
              text
              type="primary"
              @click="showNewConversationDialog = true"
            >
              + 新建对话
            </el-button>
          </template>
        </el-select>
        <el-button @click="handleNewConversation">新建对话</el-button>
      </div>

      <!-- 消息列表 -->
      <div class="messages-container" ref="messagesContainer">
        <div
          v-for="message in messages"
          :key="message.id"
          :class="['message', message.role]"
        >
          <div class="message-content">
            <div class="message-avatar">
              <el-icon v-if="message.role === 'user'"><User /></el-icon>
              <el-icon v-else><ChatDotRound /></el-icon>
            </div>
            <div class="message-text">
              <div class="message-text-content">{{ message.content }}</div>
              <div class="message-time">{{ formatTime(message.created_at) }}</div>
            </div>
          </div>
        </div>
        <div v-if="isStreaming" class="message assistant streaming">
          <div class="message-content">
            <div class="message-avatar">
              <el-icon><ChatDotRound /></el-icon>
            </div>
            <div class="message-text">
              <div class="message-text-content">{{ streamingText }}<span class="cursor">|</span></div>
            </div>
          </div>
        </div>
        <el-empty v-if="messages.length === 0 && !isStreaming" description="开始与AI助手对话吧" />
      </div>

      <!-- 输入框 -->
      <div class="input-container">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          placeholder="输入您的问题，例如：当前黄金价格是多少？"
          @keydown.enter.prevent="handleSendMessage"
          :disabled="isStreaming || !currentConversationId"
        />
        <el-button
          type="primary"
          @click="handleSendMessage"
          :loading="isStreaming"
          :disabled="!inputMessage.trim() || !currentConversationId"
          style="margin-top: 10px"
        >
          发送
        </el-button>
      </div>
    </el-card>

    <!-- 新建对话对话框 -->
    <el-dialog v-model="showNewConversationDialog" title="新建对话" width="400px">
      <el-form>
        <el-form-item label="对话标题">
          <el-input v-model="newConversationTitle" placeholder="请输入对话标题" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showNewConversationDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateConversation">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { chatApi } from '@/api/chat'
import type { Conversation, Message } from '@/api/chat'

const conversations = ref<Conversation[]>([])
const currentConversationId = ref<string>('')
const messages = ref<Message[]>([])
const inputMessage = ref('')
const isStreaming = ref(false)
const streamingText = ref('')
const messagesContainer = ref<HTMLElement | null>(null)
const showNewConversationDialog = ref(false)
const newConversationTitle = ref('')

// 格式化时间
const formatTime = (timeStr: string) => {
  const date = new Date(timeStr)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

// 获取对话列表
const fetchConversations = async () => {
  try {
    const res = await chatApi.getConversations()
    conversations.value = res.data
    if (conversations.value.length > 0 && !currentConversationId.value) {
      currentConversationId.value = conversations.value[0].id
      await fetchMessages()
    }
  } catch (error) {
    ElMessage.error('获取对话列表失败')
  }
}

// 获取消息
const fetchMessages = async () => {
  if (!currentConversationId.value) return

  try {
    const res = await chatApi.getConversation(currentConversationId.value)
    messages.value = res.data.messages || []
    scrollToBottom()
  } catch (error) {
    ElMessage.error('获取消息失败')
  }
}

// 对话变更
const handleConversationChange = () => {
  fetchMessages()
}

// 新建对话
const handleNewConversation = () => {
  newConversationTitle.value = `对话 ${conversations.value.length + 1}`
  showNewConversationDialog.value = true
}

// 创建对话
const handleCreateConversation = async () => {
  try {
    const res = await chatApi.createConversation(newConversationTitle.value)
    conversations.value.unshift(res.data)
    currentConversationId.value = res.data.id
    messages.value = []
    showNewConversationDialog.value = false
    ElMessage.success('对话创建成功')
  } catch (error) {
    ElMessage.error('创建对话失败')
  }
}

// 发送消息
const handleSendMessage = async () => {
  if (!inputMessage.value.trim() || !currentConversationId.value || isStreaming.value) {
    return
  }

  const userMessage = inputMessage.value.trim()
  inputMessage.value = ''

  // 添加用户消息
  const newUserMessage: Message = {
    id: Date.now().toString(),
    role: 'user',
    content: userMessage,
    created_at: new Date().toISOString(),
  }
  messages.value.push(newUserMessage)
  scrollToBottom()

  // 开始流式响应
  isStreaming.value = true
  streamingText.value = ''

  try {
    let assistantMessage: Message | null = null

    await chatApi.sendMessage(currentConversationId.value, userMessage, (chunk) => {
      streamingText.value += chunk

      // 创建助手消息（只创建一次）
      if (!assistantMessage) {
        assistantMessage = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: '',
          created_at: new Date().toISOString(),
        }
        messages.value.push(assistantMessage)
      }

      // 更新助手消息内容
      assistantMessage.content = streamingText.value
      scrollToBottom()
    })

    // 流式响应完成
    isStreaming.value = false
    streamingText.value = ''
  } catch (error) {
    isStreaming.value = false
    streamingText.value = ''
    ElMessage.error('发送消息失败')
  }
}

onMounted(() => {
  fetchConversations()
})
</script>

<style scoped>
.chat-container {
  height: calc(100vh - 120px);
}

.chat-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.chat-header {
  padding: 15px 0;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f7fa;
}

.message {
  margin-bottom: 20px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.assistant {
  justify-content: flex-start;
}

.message-content {
  display: flex;
  gap: 10px;
  max-width: 70%;
}

.message.user .message-content {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.message.user .message-avatar {
  background: #409eff;
  color: #fff;
}

.message.assistant .message-avatar {
  background: #67c23a;
  color: #fff;
}

.message-text {
  display: flex;
  flex-direction: column;
}

.message.user .message-text {
  align-items: flex-end;
}

.message-text-content {
  padding: 10px 15px;
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  line-height: 1.6;
  word-wrap: break-word;
}

.message.user .message-text-content {
  background: #409eff;
  color: #fff;
}

.message.time {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.message.streaming .message-text-content {
  background: #f0f9ff;
}

.cursor {
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  51%, 100% {
    opacity: 0;
  }
}

.input-container {
  padding: 15px 0;
  border-top: 1px solid #f0f0f0;
}
</style>