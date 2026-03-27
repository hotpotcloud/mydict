<script setup lang="ts">
interface Word {
  id: number
  word: string
  phonetic_us: string | null
  definition: string
}

defineProps<{ words: Word[]; isDark?: boolean }>()
const emit = defineEmits<{
  (e: 'select', word: Word): void
  (e: 'remove', wordId: number): void
}>()
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-xl shadow transition-colors">
    <div class="px-6 py-4 border-b border-gray-100 dark:border-gray-700 flex items-center justify-between">
      <h2 class="text-lg font-semibold text-gray-800 dark:text-white">⭐ 我的收藏</h2>
      <span class="text-sm text-gray-400 dark:text-gray-500">{{ words.length }} 个单词</span>
    </div>
    <div v-if="words.length === 0" class="p-10 text-center text-gray-400 dark:text-gray-500">
      <div class="text-3xl mb-2">⭐</div>
      <p>还没有收藏的单词</p>
      <p class="text-xs mt-1">查询单词后点击 ☆ 收藏</p>
    </div>
    <div v-else class="divide-y divide-gray-50 dark:divide-gray-700">
      <div
        v-for="word in words"
        :key="word.id"
        class="px-6 py-3.5 hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors flex items-center justify-between group"
      >
        <div
          @click="emit('select', word)"
          class="flex items-center gap-3 flex-1 cursor-pointer"
        >
          <span class="font-medium text-gray-800 dark:text-white group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">{{ word.word }}</span>
          <span v-if="word.phonetic_us" class="text-gray-400 dark:text-gray-500 text-xs">{{ word.phonetic_us }}</span>
        </div>
        <div class="flex items-center gap-4">
          <span class="text-gray-400 dark:text-gray-500 text-sm truncate max-w-xs">{{ word.definition }}</span>
          <button
            @click.stop="emit('remove', word.id)"
            class="text-gray-300 dark:text-gray-600 hover:text-red-500 dark:hover:text-red-400 transition-colors opacity-0 group-hover:opacity-100 text-lg"
          >✕</button>
        </div>
      </div>
    </div>
  </div>
</template>
