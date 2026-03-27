<script setup lang="ts">
interface Word {
  id: number
  word: string
  phonetic_us: string | null
  phonetic_uk: string | null
  definition: string
}

defineProps<{
  words: Word[]
}>()

const emit = defineEmits<{
  (e: 'select', word: Word): void
  (e: 'remove', wordId: number): void
}>()
</script>

<template>
  <div class="bg-white rounded-lg shadow">
    <div class="px-6 py-4 border-b">
      <h2 class="text-xl font-semibold text-gray-800">我的收藏</h2>
    </div>
    <div v-if="words.length === 0" class="p-8 text-center text-gray-500">
      暂无收藏单词
    </div>
    <div v-else class="divide-y">
      <div
        v-for="word in words"
        :key="word.id"
        class="px-6 py-4 hover:bg-gray-50 transition-colors"
      >
        <div class="flex items-center justify-between">
          <div
            @click="emit('select', word)"
            class="flex-1 cursor-pointer"
          >
            <span class="font-medium text-lg text-gray-800">{{ word.word }}</span>
            <span v-if="word.phonetic_us" class="ml-3 text-gray-400 text-sm">{{ word.phonetic_us }}</span>
          </div>
          <div class="flex items-center gap-4">
            <span class="text-gray-500 text-sm truncate max-w-md">{{ word.definition }}</span>
            <button
              @click.stop="emit('remove', word.id)"
              class="text-red-400 hover:text-red-600 transition-colors"
            >
              删除
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
