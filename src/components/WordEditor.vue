<script setup lang="ts">
import { ref, watch } from 'vue'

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

interface WordForm {
  word: string
  phonetic_us: string
  phonetic_uk: string
  definition: string
  examples: string
  collocations: string
  etymology: string
  difficulty: number
}

const props = defineProps<{
  word?: Word | null
  visible: boolean
  isDark?: boolean
}>()

const emit = defineEmits<{
  (e: 'save', form: WordForm & { id?: number }): void
  (e: 'cancel'): void
}>()

const form = ref<WordForm>({
  word: '',
  phonetic_us: '',
  phonetic_uk: '',
  definition: '',
  examples: '',
  collocations: '',
  etymology: '',
  difficulty: 3,
})

watch(() => props.word, (w) => {
  if (w) {
    form.value = {
      word: w.word,
      phonetic_us: w.phonetic_us || '',
      phonetic_uk: w.phonetic_uk || '',
      definition: w.definition,
      examples: w.examples || '',
      collocations: w.collocations || '',
      etymology: w.etymology || '',
      difficulty: w.difficulty,
    }
  } else {
    form.value = { word: '', phonetic_us: '', phonetic_uk: '', definition: '', examples: '', collocations: '', etymology: '', difficulty: 3 }
  }
}, { immediate: true })

function handleSave() {
  if (!form.value.word.trim() || !form.value.definition.trim()) return
  emit('save', { ...form.value, id: props.word?.id })
}

const difficultyLabels = ['', '简单', '较简单', '中等', '较难', '困难']
</script>

<template>
  <div v-if="visible" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
    <div class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
      <!-- Header -->
      <div class="flex items-center justify-between px-6 py-4 border-b border-gray-100 dark:border-gray-700 sticky top-0 bg-white dark:bg-gray-800">
        <h2 class="text-xl font-semibold text-gray-800 dark:text-white">
          {{ word ? '✏️ 编辑词条' : '➕ 新增词条' }}
        </h2>
        <div class="flex gap-2">
          <button @click="emit('cancel')" class="px-4 py-2 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors">取消</button>
          <button @click="handleSave" class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">保存</button>
        </div>
      </div>

      <!-- Form -->
      <div class="px-6 py-4 space-y-4">
        <!-- Word -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">英文单词 *</label>
          <input v-model="form.word" type="text" placeholder="e.g. prototype"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500" />
        </div>

        <!-- Phonetics -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">美式音标</label>
            <input v-model="form.phonetic_us" type="text" placeholder="/ˈproʊtətaɪp/"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">英式音标</label>
            <input v-model="form.phonetic_uk" type="text" placeholder="/ˈprəʊtətaɪp/"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500" />
          </div>
        </div>

        <!-- Definition -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">中文释义 *</label>
          <textarea v-model="form.definition" rows="3" placeholder="n. 原型；雏形；典型"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500 resize-none" />
        </div>

        <!-- Examples -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">例句</label>
          <textarea v-model="form.examples" rows="3" placeholder="This is just a prototype, not the final product."
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500 resize-none" />
        </div>

        <!-- Collocations -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">常见搭配</label>
          <input v-model="form.collocations" type="text" placeholder="working prototype, prototype model"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500" />
        </div>

        <!-- Etymology -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">词源</label>
          <input v-model="form.etymology" type="text" placeholder="源自希腊语 prōtotypon"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500" />
        </div>

        <!-- Difficulty -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">难度等级</label>
          <div class="flex gap-3">
            <button
              v-for="level in [1,2,3,4,5]"
              :key="level"
              @click="form.difficulty = level"
              :class="[
                'flex-1 py-2 rounded-lg text-sm font-medium transition-colors',
                form.difficulty === level
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
              ]"
            >
              {{ difficultyLabels[level] }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
