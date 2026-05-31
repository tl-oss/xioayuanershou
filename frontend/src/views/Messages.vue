<template>
  <div class="messages-page">
    <Header />
    
    <main class="main-content">
      <div class="container">
        <h1 class="page-title">消息中心</h1>
        
        <div class="messages-layout">
          <aside class="conversation-list">
            <div 
              v-for="conv in conversations" 
              :key="conv.other_id"
              class="conversation-item"
              :class="{ active: selectedConversation === conv.other_id }"
              @click="selectConversation(conv)"
            >
              <el-avatar :src="conv.other_avatar" size="48" />
              <div class="conversation-info">
                <div class="conversation-header">
                  <span class="conversation-name">{{ conv.other_name }}</span>
                  <span class="conversation-time">{{ formatTime(conv.last_time) }}</span>
                </div>
                <p class="conversation-last">{{ conv.last_message }}</p>
              </div>
              <el-badge v-if="conv.unread > 0" :value="conv.unread" class="unread-badge" />
            </div>
            <el-empty v-if="conversations.length === 0" description="暂无消息" :image-size="80" />
          </aside>

          <section class="chat-area" v-if="selectedConversation">
            <div class="chat-header">
              <el-avatar :src="currentOtherAvatar" size="40" />
              <span class="chat-name">{{ currentOtherName }}</span>
            </div>
            <div class="chat-messages" ref="messagesRef">
              <div 
                v-for="msg in chatMessages" 
                :key="msg.id"
                class="chat-message"
                :class="{ 'is-mine': msg.sender_id === currentUserId }"
              >
                <el-avatar v-if="msg.sender_id !== currentUserId" :src="msg.sender_avatar" size="36" />
                <div class="message-content">
                  <p>{{ msg.content }}</p>
                  <span class="message-time">{{ formatTime(msg.created_at) }}</span>
                </div>
                <el-avatar v-if="msg.sender_id === currentUserId" :src="currentUserAvatar" size="36" />
              </div>
            </div>
            <div class="chat-input">
              <el-input
                v-model="messageInput"
                placeholder="输入消息..."
                @keyup.enter="sendMessage"
              >
                <template #append>
                  <el-button type="primary" @click="sendMessage" :disabled="!messageInput.trim()">
                    发送
                  </el-button>
                </template>
              </el-input>
            </div>
          </section>
          <section class="chat-area empty-chat" v-else>
            <el-empty description="选择一个会话开始聊天" />
          </section>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'
import Header from '../components/Header.vue'

const conversations = ref([])
const chatMessages = ref([])
const selectedConversation = ref(null)
const currentOtherName = ref('')
const currentOtherAvatar = ref('')
const currentUserId = ref(null)
const currentUserAvatar = ref('')
const messageInput = ref('')
const messagesRef = ref(null)

const fetchConversations = async () => {
  try {
    const res = await api.messages.list({})
    if (res.success) {
      conversations.value = res.data
    }
  } catch (e) {}
}

const fetchCurrentUser = async () => {
  try {
    const res = await api.auth.current()
    if (res.success) {
      currentUserId.value = res.user.id
      currentUserAvatar.value = res.user.avatar
    }
  } catch (e) {}
}

const selectConversation = async (conv) => {
  selectedConversation.value = conv.other_id
  currentOtherName.value = conv.other_name
  currentOtherAvatar.value = conv.other_avatar
  
  try {
    const res = await api.messages.list({ other_id: conv.other_id })
    if (res.success) {
      chatMessages.value = res.data
      nextTick(() => {
        if (messagesRef.value) {
          messagesRef.value.scrollTop = messagesRef.value.scrollHeight
        }
      })
      fetchConversations()
    }
  } catch (e) {}
}

const sendMessage = async () => {
  if (!messageInput.value.trim() || !selectedConversation.value) return
  
  try {
    const res = await api.messages.send({
      receiver_id: selectedConversation.value,
      content: messageInput.value.trim()
    })
    if (res.success) {
      messageInput.value = ''
      selectConversation({ other_id: selectedConversation.value, other_name: currentOtherName.value, other_avatar: currentOtherAvatar.value })
    } else {
      ElMessage.error(res.message || '发送失败')
    }
  } catch (e) {
    ElMessage.error('发送失败')
  }
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  fetchCurrentUser()
  fetchConversations()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.page-title {
  font-size: 24px;
  margin-bottom: 24px;
}

.messages-layout {
  display: flex;
  gap: 0;
  background: white;
  border-radius: 8px;
  overflow: hidden;
  height: 600px;
}

.conversation-list {
  width: 300px;
  border-right: 1px solid #eee;
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  cursor: pointer;
  border-bottom: 1px solid #f5f5f5;
  position: relative;
  transition: background 0.2s;
}

.conversation-item:hover {
  background: #f5f7fa;
}

.conversation-item.active {
  background: #ecf5ff;
}

.conversation-info {
  flex: 1;
  min-width: 0;
}

.conversation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.conversation-name {
  font-weight: 500;
}

.conversation-time {
  font-size: 12px;
  color: #999;
}

.conversation-last {
  font-size: 13px;
  color: #666;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.unread-badge {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
}

.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.chat-area.empty-chat {
  justify-content: center;
}

.chat-header {
  padding: 16px;
  border-bottom: 1px solid #eee;
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-name {
  font-weight: 500;
  font-size: 16px;
}

.chat-messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #f5f7fa;
}

.chat-message {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  align-items: flex-start;
}

.chat-message.is-mine {
  flex-direction: row-reverse;
}

.message-content {
  max-width: 60%;
}

.message-content p {
  background: white;
  padding: 10px 14px;
  border-radius: 8px;
  margin: 0 0 4px;
  word-break: break-word;
}

.chat-message.is-mine .message-content p {
  background: #409eff;
  color: white;
}

.message-time {
  font-size: 12px;
  color: #999;
}

.chat-input {
  padding: 16px;
  border-top: 1px solid #eee;
}
</style>
