<script setup lang="ts">
interface Word {
  id: number
  word: string
  phonetic_us: string | null
  phonetic_uk: string | null
  definition: string
  examples: string | null
  collocations: string | null
  etymology: string | null
  difficulty: number
  frequency: number
  created_at: string
  updated_at: string
}

defineProps<{
  word: Word
  isFuzzy: boolean
  isFavorite: boolean
}>()

const emit = defineEmits<{
  (e: 'toggleFavorite', wordId: number): void
  (e: 'edit'): void
}>()

function getDifficultyLabel(level: number): string {
  const labels = ['', '简单', '较简单', '中等', '较难', '困难']
  return labels[level] || '未知'
}

function getDifficultyColor(level: number): string {
  const colors = ['', 'text-green-500', 'text-lime-500', 'text-yellow-500', 'text-orange-500', 'text-red-500']
  return colors[level] || 'text-gray-500'
}
</script>

<template>
  <div class="bg-white rounded-lg shadow-lg overflow-hidden">
    <!-- Header -->
    <div class="bg-gradient-to-r from-blue-500 to-blue-600 px-6 py-4">
      <div class="flex items-start justify-between">
        <div>
          <h2 class="text-3xl font-bold text-white">{{ word.word }}</h2>
          <div class="mt-2 text-blue-100">
            <span v-if="word.phonetic_us" class="mr-4">美 {{ word.phonetic_us }}</span>
            <span v-if="word.phonetic_uk">英 {{ word.phonetic_uk }}</span>
          </div>
        </div>
        <button
          @click="emit('toggleFavorite', word.id)"
          :class="['text-2xl transition-transform hover:scale-110', isFavorite ? 'text-yellow-300' : 'text-white/70']"
        >
          {{ isFavorite ? '★' : '☆' }}
        </button>
        <button
          @click="emit('edit')"
          class="text-white/70 hover:text-white text-sm px-2 py-1 rounded hover:bg-white/20 transition-colors"
        >
          ✏️ 编辑
        </button>
      </div>
    </div>

    <!-- Content -->
    <div class="p-6">
      <!-- Tags -->
      <div class="flex items-center gap-3 mb-4">
        <span
          v-if="isFuzzy"
          class="px-2 py-1 text-xs bg-yellow-100 text-yellow-700 rounded"
        >
          模糊匹配
        </span>
        <span :class="['text-sm', getDifficultyColor(word.difficulty)]">
          难度: {{ getDifficultyLabel(word.difficulty) }}
        </span>
        <span class="text-sm text-gray-400">
          查询 {{ word.frequency }} 次
        </span>
      </div>

      <!-- Definition -->
      <div class="mb-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-2">释义</h3>
        <p class="text-gray-700 text-lg leading-relaxed">{{ word.definition }}</p>
      </div>

      <!-- Examples -->
      <div v-if="word.examples" class="mb-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-2">例句</h3>
        <p class="text-gray-600 bg-gray-50 rounded-lg p-4 italic">"{{ word.examples }}"</p>
      </div>

      <!-- Collocations -->
      <div v-if="word.collocations" class="mb-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-2">常见搭配</h3>
        <p class="text-gray-600">{{ word.collocations }}</p>
      </div>

      <!-- Etymology -->
      <div v-if="word.etymology" class="mb-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-2">词源</h3>
        <p class="text-gray-600 text-sm">{{ word.etymology }}</p>
      </div>
    </div>
  </div>
</template>
