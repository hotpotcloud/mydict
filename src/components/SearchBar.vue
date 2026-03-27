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
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
  (e: 'search', value: string): void
  (e: 'input', value: string): void
  (e: 'select', word: Word): void
  (e: 'blur'): void
}>()

const inputRef = ref<HTMLInputElement | null>(null)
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
    if (selectedIndex.value < props.suggestions.length - 1) {
      selectedIndex.value++
    }
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    if (selectedIndex.value > 0) {
      selectedIndex.value--
    }
  } else if (e.key === 'Escape') {
    emit('blur')
  }
}

function selectSuggestion(word: Word) {
  emit('select', word)
}

watch(() => props.showSuggestions, () => {
  selectedIndex.value = -1
})
</script>

<template>
  <div class="relative">
    <div class="relative">
      <input
        id="search-input"
        ref="inputRef"
        type="text"
        :value="modelValue"
        @input="handleInput"
        @keydown="handleKeydown"
        @blur="emit('blur')"
        placeholder="输入单词查询..."
        class="w-full px-4 py-3 text-lg border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        autofocus
      />
      <button
        v-if="modelValue"
        @click="emit('update:modelValue', ''); emit('search', '')"
        class="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
      >
        ✕
      </button>
      <div v-if="isLoading" class="absolute right-4 top-1/2 -translate-y-1/2">
        <div class="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
      </div>
    </div>

    <!-- Suggestions Dropdown -->
    <div
      v-if="showSuggestions && suggestions.length > 0"
      class="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg overflow-hidden"
    >
      <div
        v-for="(word, index) in suggestions"
        :key="word.id"
        @click="selectSuggestion(word)"
        :class="[
          'px-4 py-3 cursor-pointer transition-colors',
          index === selectedIndex ? 'bg-blue-50' : 'hover:bg-gray-50'
        ]"
      >
        <span class="font-medium text-gray-800">{{ word.word }}</span>
        <span class="ml-3 text-gray-500 text-sm truncate">{{ word.definition }}</span>
      </div>
    </div>
  </div>
</template>
