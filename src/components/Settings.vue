<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import { enable, disable, isEnabled } from '@tauri-apps/plugin-autostart'

const autostartEnabled = ref(false)
const loading = ref(false)
const saved = ref(false)

async function checkAutostart() {
  try {
    autostartEnabled.value = await isEnabled()
  } catch (e) {
    console.error('Failed to check autostart:', e)
  }
}

async function toggleAutostart() {
  loading.value = true
  try {
    if (autostartEnabled.value) {
      await enable()
    } else {
      await disable()
    }
    saved.value = true
    setTimeout(() => { saved.value = false }, 2000)
  } catch (e) {
    console.error('Failed to toggle autostart:', e)
    autostartEnabled.value = !autostartEnabled.value // revert
  }
  loading.value = false
}

onMounted(() => {
  checkAutostart()
})
</script>

<template>
  <div class="settings-container p-6 max-w-2xl mx-auto">
    <h2 class="text-2xl font-bold mb-6 text-gray-800 dark:text-gray-100">设置</h2>
    
    <div class="space-y-6">
      <!-- 开机启动 -->
      <div class="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm border border-gray-200 dark:border-gray-700">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="font-medium text-gray-900 dark:text-gray-100">开机自动启动</h3>
            <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">登录 Windows 时自动启动词典</p>
          </div>
          <label class="relative inline-flex items-center cursor-pointer">
            <input 
              type="checkbox" 
              v-model="autostartEnabled" 
              @change="toggleAutostart"
              :disabled="loading"
              class="sr-only peer"
            >
            <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 dark:peer-focus:ring-blue-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full rtl:peer-checked:after:-translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:start-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-blue-600"></div>
          </label>
        </div>
        <div v-if="saved" class="mt-2 text-sm text-green-600 dark:text-green-400">
          ✓ 已保存
        </div>
      </div>

      <!-- 关于 -->
      <div class="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm border border-gray-200 dark:border-gray-700">
        <h3 class="font-medium text-gray-900 dark:text-gray-100 mb-2">关于</h3>
        <p class="text-sm text-gray-500 dark:text-gray-400">
          本地英汉词典 v0.1.0<br>
          基于 Tauri 2 + Vue 3 构建<br>
          词库来源：简明英汉汉英词典（118万词条）
        </p>
      </div>

      <!-- 数据库信息 -->
      <div class="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm border border-gray-200 dark:border-gray-700">
        <h3 class="font-medium text-gray-900 dark:text-gray-100 mb-2">数据库</h3>
        <p class="text-sm text-gray-500 dark:text-gray-400">
          数据存储在本地，无需联网即可使用<br>
          路径：%APPDATA%\com.dict.app\dict.db
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.settings-container {
  min-height: calc(100vh - 120px);
}
</style>
