<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import SearchBar from './components/SearchBar.vue'
import WordCard from './components/WordCard.vue'
import HistoryList from './components/HistoryList.vue'
import FavoritesList from './components/FavoritesList.vue'
import WordEditor from './components/WordEditor.vue'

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

type Tab = 'search' | 'history' | 'favorites'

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

// Load initial data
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

  isLoading.value
  try {
    const result = await invoke<SearchResult | null>('search_word', { query })
    searchResult.value = result
    showSuggestions.value = false
    if (!result) {
      suggestions.value = []
    }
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
}

async function toggleFavorite(wordId: number) {
  try {
    const isFav = await invoke<boolean>('toggle_favorite', { wordId })
    if (isFav) {
      favorites.value.add(wordId)
    } else {
      favorites.value.delete(wordId)
    }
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
    // Refresh if currently viewing this word
    if (searchResult.value?.word.id === form.id) {
      await handleSearch(form.word)
    }
  } catch (e) {
    console.error('Save failed:', e)
  }
}

// Keyboard shortcuts
function handleKeydown(e: KeyboardEvent) {
  if (e.ctrlKey && e.key === 'f') {
    e.preventDefault()
    const input = document.querySelector<HTMLInputElement>('#search-input')
    input?.focus()
  }
  if (e.key === 'Escape') {
    searchQuery.value = ''
    searchResult.value = null
    showSuggestions.value = false
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
})
</script>

<template>
  <div class="min-h-screen bg-gray-100">
    <!-- Header -->
    <header class="bg-white shadow-sm border-b">
      <div class="max-w-4xl mx-auto px-4 py-4">
        <div class="flex items-center justify-between mb-4">
          <h1 class="text-2xl font-bold text-gray-800">📖 本地英汉词典</h1>
          <div class="flex gap-2">
            <button
              @click="setTab('search')"
              :class="['px-4 py-2 rounded-lg transition-colors', currentTab === 'search' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200']"
            >
              查询
            </button>
            <button
              @click="setTab('history')"
              :class="['px-4 py-2 rounded-lg transition-colors', currentTab === 'history' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200']"
            >
              历史
            </button>
            <button
              @click="setTab('favorites')"
              :class="['px-4 py-2 rounded-lg transition-colors', currentTab === 'favorites' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200']"
            >
              收藏
            </button>
            <button
              @click="openEditor()"
              class="px-4 py-2 rounded-lg bg-green-500 text-white hover:bg-green-600 transition-colors"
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
          @search="handleSearch"
          @input="handleInput"
          @select="selectSuggestion"
          @blur="showSuggestions = false"
        />
      </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-4xl mx-auto px-4 py-6">
      <!-- Search Results -->
      <div v-if="currentTab === 'search'">
        <WordCard
          v-if="searchResult"
          :word="searchResult.word"
          :is-fuzzy="searchResult.is_fuzzy"
          :is-favorite="isFavorite(searchResult.word.id)"
          @toggle-favorite="toggleFavorite"
          @edit="openEditor(searchResult!.word)"
        />
        <div v-else-if="searchQuery && !isLoading" class="bg-white rounded-lg shadow p-8 text-center text-gray-500">
          未找到单词 "{{ searchQuery }}"
        </div>
        <div v-else-if="!searchQuery" class="bg-white rounded-lg shadow p-8 text-center text-gray-500">
          输入单词开始查询
        </div>
      </div>

      <!-- History -->
      <HistoryList
        v-if="currentTab === 'history'"
        :words="filteredHistory"
        @select="selectHistory"
      />

      <!-- Favorites -->
      <FavoritesList
        v-if="currentTab === 'favorites'"
        :words="allFavorites"
        @select="selectHistory"
        @remove="toggleFavorite"
      />
    </main>

    <!-- Footer -->
    <footer class="text-center text-gray-400 text-sm py-4">
      <p>快捷键: Ctrl+F 聚焦搜索 | Esc 清空 | Ctrl+D 收藏</p>
    </footer>

    <!-- Word Editor Modal -->
    <WordEditor
      :visible="showEditor"
      :word="editingWord"
      @save="handleSave"
      @cancel="showEditor = false"
    />
  </div>
</template>
