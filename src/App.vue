<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import SearchBar from './components/SearchBar.vue'
import WordCard from './components/WordCard.vue'
import HistoryList from './components/HistoryList.vue'
import FavoritesList from './components/FavoritesList.vue'
import WordEditor from './components/WordEditor.vue'
import Settings from './components/Settings.vue'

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

interface SearchResult {
  word: Word
  is_fuzzy: boolean
}

type Tab = 'search' | 'history' | 'favorites' | 'settings'

const currentTab = ref<Tab>('search')
const searchQuery = ref('')
const searchResult = ref<SearchResult | null>(null)
const suggestions = ref<Word[]>([])
const isLoading = ref(false)
const showSuggestions = ref(false)
const favorites = ref<Set<number>>(new Set())
const filteredHistory = ref<Word[]>([])
const allFavorites = ref<Word[]>([])
const showEditor = ref(false)
const editingWord = ref<Word | null>(null)

// Dark mode
const isDark = ref(localStorage.getItem('theme') === 'dark')
watch(isDark, (val) => {
  document.documentElement.classList.toggle('dark', val)
  localStorage.setItem('theme', val ? 'dark' : 'light')
}, { immediate: true })

function toggleDark() {
  isDark.value = !isDark.value
}

onMounted(async () => {
  await loadHistory()
  await loadFavorites()
})

async function loadHistory() {
  try {
    filteredHistory.value = await invoke<Word[]>('get_history')
  } catch (e) {
    console.error('Failed to load history:', e)
  }
}

async function loadFavorites() {
  try {
    allFavorites.value = await invoke<Word[]>('get_favorites')
    favorites.value = new Set(allFavorites.value.map(w => w.id))
  } catch (e) {
    console.error('Failed to load favorites:', e)
  }
}

async function handleSearch(query: string) {
  if (!query.trim()) {
    searchResult.value = null
    suggestions.value = []
    return
  }
  isLoading.value = true
  try {
    const result = await invoke<SearchResult | null>('search_word', { query })
    searchResult.value = result
    showSuggestions.value = false
    if (!result) suggestions.value = []
    await loadHistory()
  } catch (e) {
    console.error('Search failed:', e)
  } finally {
    isLoading.value = false
  }
}

async function handleInput(query: string) {
  searchQuery.value = query
  if (!query.trim()) {
    suggestions.value = []
    showSuggestions.value = false
    return
  }
  try {
    suggestions.value = await invoke<Word[]>('get_word_suggestions', { query })
    showSuggestions.value = suggestions.value.length > 0
  } catch (e) {
    console.error('Suggestions failed:', e)
  }
}

function selectSuggestion(word: Word) {
  searchQuery.value = word.word
  searchResult.value = { word, is_fuzzy: false }
  showSuggestions.value = false
}

function selectHistory(word: Word) {
  searchQuery.value = word.word
  searchResult.value = { word, is_fuzzy: false }
  currentTab.value = 'search'
}

async function toggleFavorite(wordId: number) {
  try {
    const isFav = await invoke<boolean>('toggle_favorite', { wordId })
    if (isFav) favorites.value.add(wordId)
    else favorites.value.delete(wordId)
    await loadFavorites()
  } catch (e) {
    console.error('Toggle favorite failed:', e)
  }
}

function isFavorite(wordId: number): boolean {
  return favorites.value.has(wordId)
}

function setTab(tab: Tab) {
  currentTab.value = tab
}

function openEditor(word?: Word) {
  editingWord.value = word || null
  showEditor.value = true
}

async function handleSave(form: any) {
  try {
    if (form.id) {
      await invoke('update_word', {
        id: form.id,
        word: form.word,
        phoneticUs: form.phonetic_us || null,
        phoneticUk: form.phonetic_uk || null,
        definition: form.definition,
        examples: form.examples || null,
        collocations: form.collocations || null,
        etymology: form.etymology || null,
        difficulty: form.difficulty,
      })
    } else {
      await invoke('add_word', {
        word: form.word,
        phoneticUs: form.phonetic_us || null,
        phoneticUk: form.phonetic_uk || null,
        definition: form.definition,
        examples: form.examples || null,
        collocations: form.collocations || null,
        etymology: form.etymology || null,
        difficulty: form.difficulty,
      })
    }
    showEditor.value = false
    if (searchResult.value?.word.id === form.id) {
      await handleSearch(form.word)
    }
  } catch (e) {
    console.error('Save failed:', e)
  }
}

function handleKeydown(e: KeyboardEvent) {
  if (e.ctrlKey && e.key === 'f') {
    e.preventDefault()
    document.querySelector<HTMLInputElement>('#search-input')?.focus()
  }
  if (e.key === 'Escape') {
    searchQuery.value = ''
    searchResult.value = null
    showSuggestions.value = false
  }
  if (e.ctrlKey && e.key === 'd' && searchResult.value) {
    e.preventDefault()
    toggleFavorite(searchResult.value.word.id)
  }
}

onMounted(() => window.addEventListener('keydown', handleKeydown))
onUnmounted(() => window.removeEventListener('keydown', handleKeydown))
</script>

<template>
  <div class="min-h-screen bg-gray-100 dark:bg-gray-900 transition-colors duration-300">
    <!-- Header -->
    <header class="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700 sticky top-0 z-10">
      <div class="max-w-4xl mx-auto px-4 py-3">
        <div class="flex items-center justify-between mb-3">
          <h1 class="text-xl font-bold text-gray-800 dark:text-white flex items-center gap-2">
            📖 <span>本地英汉词典</span>
          </h1>
          <div class="flex items-center gap-2">
            <!-- Dark mode toggle -->
            <button
              @click="toggleDark"
              class="w-9 h-9 flex items-center justify-center rounded-lg bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-yellow-300 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
              :title="isDark ? '切换亮色模式' : '切换暗色模式'"
            >
              {{ isDark ? '☀️' : '🌙' }}
            </button>

            <!-- Tabs -->
            <div class="flex gap-1 bg-gray-100 dark:bg-gray-700 rounded-lg p-1">
              <button
                v-for="tab in [{ id: 'search', label: '🔍 查询' }, { id: 'history', label: '🕐 历史' }, { id: 'favorites', label: '⭐ 收藏' }, { id: 'settings', label: '⚙️ 设置' }]"
                :key="tab.id"
                @click="setTab(tab.id as Tab)"
                :class="[
                  'px-3 py-1.5 rounded-md text-sm font-medium transition-colors',
                  currentTab === tab.id
                    ? 'bg-white dark:bg-gray-600 text-blue-600 dark:text-blue-400 shadow-sm'
                    : 'text-gray-600 dark:text-gray-300 hover:text-gray-800 dark:hover:text-white'
                ]"
              >
                {{ tab.label }}
              </button>
            </div>

            <!-- Add word button -->
            <button
              @click="openEditor()"
              class="px-3 py-1.5 rounded-lg bg-green-500 text-white text-sm font-medium hover:bg-green-600 transition-colors"
            >
              ＋ 新增
            </button>
          </div>
        </div>

        <!-- Search Bar -->
        <SearchBar
          v-if="currentTab === 'search'"
          v-model="searchQuery"
          :suggestions="suggestions"
          :show-suggestions="showSuggestions"
          :is-loading="isLoading"
          :is-dark="isDark"
          @search="handleSearch"
          @input="handleInput"
          @select="selectSuggestion"
          @blur="showSuggestions = false"
        />
      </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-4xl mx-auto px-4 py-5">
      <!-- Search Results -->
      <div v-if="currentTab === 'search'">
        <WordCard
          v-if="searchResult"
          :word="searchResult.word"
          :is-fuzzy="searchResult.is_fuzzy"
          :is-favorite="isFavorite(searchResult.word.id)"
          :is-dark="isDark"
          @toggle-favorite="toggleFavorite"
          @edit="openEditor(searchResult!.word)"
        />
        <div v-else-if="searchQuery && !isLoading"
          class="bg-white dark:bg-gray-800 rounded-xl shadow p-10 text-center text-gray-400 dark:text-gray-500">
          <div class="text-4xl mb-3">🔍</div>
          <p>未找到单词 "<span class="text-gray-600 dark:text-gray-300 font-medium">{{ searchQuery }}</span>"</p>
          <button @click="openEditor()" class="mt-4 text-sm text-blue-500 hover:underline">手动添加这个词？</button>
        </div>
        <div v-else-if="!searchQuery"
          class="bg-white dark:bg-gray-800 rounded-xl shadow p-10 text-center text-gray-400 dark:text-gray-500">
          <div class="text-5xl mb-4">📖</div>
          <p class="text-lg">输入单词开始查询</p>
          <p class="text-sm mt-2">支持英文单词搜索，实时模糊匹配</p>
        </div>
      </div>

      <!-- History -->
      <HistoryList
        v-if="currentTab === 'history'"
        :words="filteredHistory"
        :is-dark="isDark"
        @select="selectHistory"
      />

      <!-- Favorites -->
      <FavoritesList
        v-if="currentTab === 'favorites'"
        :words="allFavorites"
        :is-dark="isDark"
        @select="selectHistory"
        @remove="toggleFavorite"
      />

      <!-- Settings -->
      <Settings v-if="currentTab === 'settings'" />
    </main>

    <!-- Footer -->
    <footer class="text-center text-gray-400 dark:text-gray-600 text-xs py-3">
      Ctrl+F 聚焦搜索 · Esc 清空 · Ctrl+D 收藏
    </footer>

    <!-- Word Editor Modal -->
    <WordEditor
      :visible="showEditor"
      :word="editingWord"
      :is-dark="isDark"
      @save="handleSave"
      @cancel="showEditor = false"
    />
  </div>
</template>
