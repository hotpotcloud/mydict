<script setup lang="ts">
import { ref, watch } from 'vue'

interface Word {
  id: number
  word: string
  definition: string
}

const props = defineProps<{
  modelValue: string
  suggestions: Word[]
  showSuggestions: boolean
  isLoading: boolean
  isDark?: boolean
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
  (e: 'search', value: string): void
  (e: 'input', value: string): void
  (e: 'select', word: Word): void
  (e: 'blur'): void
}>()

const selectedIndex = ref(-1)

function handleInput(e: Event) {
  const value = (e.target as HTMLInputElement).value
  emit('update:modelValue', value)
  emit('input', value)
  selectedIndex.value = -1
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter') {
    if (selectedIndex.value >= 0 && props.suggestions[selectedIndex.value]) {
      emit('select', props.suggestions[selectedIndex.value])
    } else {
      emit('search', props.modelValue)
    }
  } else if (e.key === 'ArrowDown') {
    e.preventDefault()
    if (selectedIndex.value < props.suggestions.length - 1) selectedIndex.value++
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    if (selectedIndex.value > 0) selectedIndex.value--
  } else if (e.key === 'Escape') {
    emit('blur')
  }
}

watch(() => props.showSuggestions, () => { selectedIndex.value = -1 })
</script>

<template>
  <div class="relative">
    <div class="relative">
      <span class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 text-lg">🔍</span>
      <input
        id="search-input"
        type="text"
        :value="modelValue"
        @input="handleInput"
        @keydown="handleKeydown"
        @blur="emit('blur')"
        placeholder="输入英文单词查询..."
        class="w-full pl-10 pr-10 py-2.5 text-base border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500 transition-colors"
        autofocus
      />
      <button
        v-if="modelValue && !isLoading"
        @click="emit('update:modelValue', ''); emit('search', '')"
        class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 text-lg leading-none"
      >✕</button>
      <div v-if="isLoading" class="absolute right-3 top-1/2 -translate-y-1/2">
        <div class="w-4 h-4 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
      </div>
    </div>

    <!-- Suggestions Dropdown -->
    <div
      v-if="showSuggestions && suggestions.length > 0"
      class="absolute z-20 w-full mt-1 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-600 rounded-lg shadow-xl overflow-hidden"
    >
      <div
        v-for="(word, index) in suggestions"
        :key="word.id"
        @mousedown.prevent="emit('select', word)"
        :class="[
          'px-4 py-2.5 cursor-pointer transition-colors flex items-center gap-3',
          index === selectedIndex
            ? 'bg-blue-50 dark:bg-blue-900/30'
            : 'hover:bg-gray-50 dark:hover:bg-gray-700'
        ]"
      >
        <span class="font-medium text-gray-800 dark:text-white min-w-[100px]">{{ word.word }}</span>
        <span class="text-gray-400 dark:text-gray-500 text-sm truncate">{{ word.definition }}</span>
      </div>
    </div>
  </div>
</template>
