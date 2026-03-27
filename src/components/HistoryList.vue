<script setup lang="ts">
interface Word {
  id: number
  word: string
  phonetic_us: string | null
  definition: string
}

defineProps<{ words: Word[]; isDark?: boolean }>()
const emit = defineEmits<{ (e: 'select', word: Word): void }>()
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-xl shadow transition-colors">
    <div class="px-6 py-4 border-b border-gray-100 dark:border-gray-700 flex items-center justify-between">
      <h2 class="text-lg font-semibold text-gray-800 dark:text-white">🕐 查询历史</h2>
      <span class="text-sm text-gray-400 dark:text-gray-500">{{ words.length }} 条</span>
    </div>
    <div v-if="words.length === 0" class="p-10 text-center text-gray-400 dark:text-gray-500">
      <div class="text-3xl mb-2">📭</div>
      <p>暂无查询历史</p>
    </div>
    <div v-else class="divide-y divide-gray-50 dark:divide-gray-700">
      <div
        v-for="word in words"
        :key="word.id"
        @click="emit('select', word)"
        class="px-6 py-3.5 hover:bg-gray-50 dark:hover:bg-gray-700/50 cursor-pointer transition-colors flex items-center justify-between group"
      >
        <div class="flex items-center gap-3">
          <span class="font-medium text-gray-800 dark:text-white group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">{{ word.word }}</span>
          <span v-if="word.phonetic_us" class="text-gray-400 dark:text-gray-500 text-xs">{{ word.phonetic_us }}</span>
        </div>
        <span class="text-gray-400 dark:text-gray-500 text-sm truncate max-w-xs">{{ word.definition }}</span>
      </div>
    </div>
  </div>
</template>
