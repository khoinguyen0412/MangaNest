<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const token = localStorage.getItem('token')
const history = ref([])
const loading = ref(true)
const message = ref('')

// Fetch reading history
onMounted(async () => {
  try {
    const res = await axios.get('http://127.0.0.1:8000/api/reading-history/', {
      headers: token ? { Authorization: `Token ${token}` } : undefined
    })
    history.value = res.data
    console.log('Reading history fetched:', history.value)
  } catch (err) {
    console.error('Failed to fetch reading history:', err)
    message.value = '❌ Failed to load reading history.'
  } finally {
    loading.value = false
  }
})

// Navigate to chapter
function goToChapter(mangaId, chapterId) {
  router.push(`/manga/${mangaId}/chapter/${chapterId}`)
}
</script>

<template>
  <div class="flex flex-col items-center mt-10 px-4 text-gray-900 dark:text-gray-100">
    <div class="w-full max-w-5xl">
      <h2 class="text-2xl font-bold mb-6 text-center text-[#42b983]">Your Reading History</h2>

      <div v-if="loading" class="text-center py-10 text-gray-500 dark:text-gray-400">
        Loading...
      </div>

      <div v-else-if="history.length === 0" class="text-center py-10 text-gray-500 dark:text-gray-400 italic">
        You haven't read any manga yet.
      </div>

      <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        <div
          v-for="item in history"
          :key="item.id"
          class="bg-white dark:bg-gray-800 shadow-lg rounded-2xl overflow-hidden cursor-pointer hover:shadow-xl transition"
          @click="goToChapter(item.manga, item.chapter)"
        >
          <!-- Manga Thumbnail -->
          <img
            :src="item.manga_thumbnail || 'https://via.placeholder.com/300x400?text=No+Image'"
            :alt="item.manga_title"
            class="w-full h-48 object-cover"
          />

          <!-- Manga Info -->
          <div class="p-4">
            <h3 class="text-lg font-semibold text-[#42b983] truncate">{{ item.manga_title }}</h3>
            <p class="text-sm text-gray-600 dark:text-gray-400 truncate">Chapter {{ item.chapter_number }}: {{ item.chapter_title }}</p>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">Last read: {{ new Date(item.last_read).toLocaleDateString() }}</p>
          </div>
        </div>
      </div>

      <p v-if="message" class="text-center mt-6 font-semibold text-red-500">{{ message }}</p>
    </div>
  </div>
</template>
