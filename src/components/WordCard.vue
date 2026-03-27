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
  isDark?: boolean
}>()

const emit = defineEmits<{
  (e: 'toggleFavorite', wordId: number): void
  (e: 'edit'): void
}>()

const difficultyLabels = ['', '简单', '较简单', '中等', '较难', '困难']
const difficultyColors = ['', 'text-green-500', 'text-lime-500', 'text-yellow-500', 'text-orange-500', 'text-red-500']
const difficultyBg = ['', 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400',
  'bg-lime-100 dark:bg-lime-900/30 text-lime-700 dark:text-lime-400',
  'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400',
  'bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-400',
  'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400']
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-xl shadow-lg overflow-hidden transition-colors">
    <!-- Header gradient -->
    <div class="bg-gradient-to-r from-blue-500 to-indigo-600 dark:from-blue-700 dark:to-indigo-800 px-6 py-5">
      <div class="flex items-start justify-between">
        <div class="flex-1">
          <h2 class="text-3xl font-bold text-white tracking-wide">{{ word.word }}</h2>
          <div class="mt-2 flex flex-wrap gap-3 text-blue-100 text-sm">
            <span v-if="word.phonetic_us">🇺🇸 {{ word.phonetic_us }}</span>
            <span v-if="word.phonetic_uk">🇬🇧 {{ word.phonetic_uk }}</span>
          </div>
        </div>
        <div class="flex items-center gap-2 ml-4">
          <button
            @click="emit('edit')"
            class="px-3 py-1.5 text-sm bg-white/20 hover:bg-white/30 text-white rounded-lg transition-colors"
          >✏️ 编辑</button>
          <button
            @click="emit('toggleFavorite', word.id)"
            :class="['text-2xl transition-all hover:scale-125', isFavorite ? 'text-yellow-300 drop-shadow' : 'text-white/60 hover:text-white']"
          >{{ isFavorite ? '★' : '☆' }}</button>
        </div>
      </div>
    </div>

    <!-- Content -->
    <div class="p-6 space-y-5">
      <!-- Tags row -->
      <div class="flex flex-wrap items-center gap-2">
        <span v-if="isFuzzy" class="px-2 py-0.5 text-xs bg-yellow-100 dark:bg-yellow-900/40 text-yellow-700 dark:text-yellow-400 rounded-full">模糊匹配</span>
        <span :class="['px-2 py-0.5 text-xs rounded-full font-medium', difficultyBg[word.difficulty]]">
          {{ difficultyLabels[word.difficulty] }}
        </span>
        <span class="px-2 py-0.5 text-xs bg-gray-100 dark:bg-gray-700 text-gray-500 dark:text-gray-400 rounded-full">
          查询 {{ word.frequency }} 次
        </span>
      </div>

      <!-- Definition -->
      <div>
        <h3 class="text-xs font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-wider mb-2">释义</h3>
        <p class="text-gray-800 dark:text-gray-100 text-lg leading-relaxed">{{ word.definition }}</p>
      </div>

      <!-- Examples -->
      <div v-if="word.examples">
        <h3 class="text-xs font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-wider mb-2">例句</h3>
        <div class="bg-blue-50 dark:bg-blue-900/20 border-l-4 border-blue-400 dark:border-blue-600 rounded-r-lg px-4 py-3">
          <p class="text-gray-700 dark:text-gray-300 italic text-sm leading-relaxed">{{ word.examples }}</p>
        </div>
      </div>

      <!-- Collocations -->
      <div v-if="word.collocations">
        <h3 class="text-xs font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-wider mb-2">常见搭配</h3>
        <div class="flex flex-wrap gap-2">
          <span
            v-for="col in word.collocations.split(',')"
            :key="col"
            class="px-3 py-1 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-full text-sm"
          >{{ col.trim() }}</span>
        </div>
      </div>

      <!-- Etymology -->
      <div v-if="word.etymology">
        <h3 class="text-xs font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-wider mb-2">词源</h3>
        <p class="text-gray-500 dark:text-gray-400 text-sm">{{ word.etymology }}</p>
      </div>
    </div>
  </div>
</template>
