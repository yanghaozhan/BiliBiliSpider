<template>
  <div class="container">
    <h1>B站视频极速下载器</h1>
    
    <div class="input-group">
      <!-- 绑定输入框的内容 -->
      <input 
        v-model="videoUrl" 
        type="text" 
        placeholder="请粘贴 B站 视频完整链接或 BV 号" 
        :disabled="isLoading"
        @keyup.enter="downloadVideo"
      />
      <!-- 点击按钮触发下载 -->
      <button @click="downloadVideo" :disabled="isLoading">
        {{ isLoading ? '正在下载中...' : '开始下载' }}
      </button>
    </div>

    <!-- 提示信息展示区 -->
    <p v-if="message" :class="['message', isSuccess ? 'success' : 'error']">
      {{ message }}
    </p>
  </div>
</template>

<script setup>
import { ref } from 'vue'

// 定义响应式变量
const videoUrl = ref('')
const isLoading = ref(false)
const message = ref('')
const isSuccess = ref(false)

// 核心下载函数
const downloadVideo = async () => {
  if (!videoUrl.value) {
    message.value = '请先输入 B站视频网址或 BV 号！'
    isSuccess.value = false
    return
  }

  isLoading.value = true
  message.value = '正在解析并下载视频，请稍候（千万别关后端窗口）...'
  isSuccess.value = false

  try {
    // 请求咱们刚才写的 FastAPI 后端接口
    const response = await fetch('http://127.0.0.1:8000/api/download', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ url: videoUrl.value }) 
    })

    const data = await response.json()

    if (response.ok) {
      message.value = `🎉 下载成功！文件保存在：${data.file_path}`
      isSuccess.value = true
    } else {
      message.value = `❌ 失败：${data.detail}`
      isSuccess.value = false
    }
  } catch (error) {
    message.value = '❌ 网络请求失败，请检查后端服务是否启动！'
    isSuccess.value = false
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
/* 下面全是界面的美化样式 */
body {
  background-color: #f4f5f7;
  font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  margin: 0;
}

.container {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 600px;
  text-align: center;
}

h1 {
  color: #fb7299; /* B站主题粉色 */
  margin-bottom: 30px;
}

.input-group {
  display: flex;
  gap: 10px;
}

input {
  flex: 1;
  padding: 12px 15px;
  border: 1px solid #ccc;
  border-radius: 8px;
  font-size: 16px;
  outline: none;
  transition: border-color 0.3s;
}

input:focus {
  border-color: #fb7299;
}

button {
  padding: 12px 24px;
  background-color: #fb7299;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

button:hover:not(:disabled) {
  background-color: #e05a7f;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.message {
  margin-top: 20px;
  padding: 15px;
  border-radius: 8px;
  font-size: 14px;
  word-break: break-all;
}

.message.success {
  background-color: #e8f5e9;
  color: #2e7d32;
  border: 1px solid #a5d6a7;
}

.message.error {
  background-color: #ffebee;
  color: #c62828;
  border: 1px solid #ef9a9a;
}
</style>