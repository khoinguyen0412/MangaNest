<script setup>
import { ref, onMounted } from 'vue'
import { useRoute,useRouter} from 'vue-router'
import axios from 'axios'

const route = useRoute()
const token = localStorage.getItem('token')
const isBookmarked = ref(false)
const mangaId = route.params.id
const manga = ref(null)
const chapters = ref([])

onMounted(async () => {
  fetchBookmarkStatus()
  try {
    const response = await axios.get(`http://127.0.0.1:8000/api/manga/${mangaId}/`)
    manga.value = response.data
    chapters.value = response.data.chapters || []
  } catch (err) {
    console.error('Failed to fetch manga details:', err)
  }
})


function formatDate(dateStr) {
  const date = new Date(dateStr)
  return date.toLocaleString() // e.g., "10/30/2025, 4:31:29 AM"
  
}

const fetchBookmarkStatus = async () => {
  if (!token) return
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/bookmarks/', {
      headers: { Authorization: `Token ${token}` }
    })
    // Check if this manga is already bookmarked
    isBookmarked.value = response.data.some(b => b.manga === parseInt(route.params.id))
  } catch (err) {
    console.error('Failed to fetch bookmarks:', err)
  }
}

const toggleBookmark = async () => {
  if (!token) {
    alert('You must be logged in to bookmark.')
    return
  }

  try {
    if (isBookmarked.value) {
      // Unbookmark: find and delete
      const response = await axios.get('http://127.0.0.1:8000/api/bookmarks/', {
        headers: { Authorization: `Token ${token}` }
      })
      const bookmark = response.data.find(b => b.manga === parseInt(route.params.id))
      if (bookmark) {
        await axios.delete(`http://127.0.0.1:8000/api/bookmarks/${bookmark.id}/`, {
          headers: { Authorization: `Token ${token}` }
        })
      }
      isBookmarked.value = false
    } else {
      // Add bookmark
      await axios.post(
        'http://127.0.0.1:8000/api/bookmarks/',
        { manga: parseInt(route.params.id) },
        { headers: { Authorization: `Token ${token}` } }
      )
      isBookmarked.value = true
    }
  } catch (err) {
    console.error('Failed to toggle bookmark:', err)
  }
}

</script>

<template>
<link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">
<div class="max-w-4xl mx-auto p-4 bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-500">
    <!-- Manga Info Box -->
    <div class="bg-white dark:bg-gray-800 shadow-lg rounded-2xl p-6 flex flex-col lg:flex-row gap-6">
      <!-- Thumbnail -->
      <div class="flex-shrink-0">
        <img
          v-if="manga?.thumbnail_url"
          :src="manga.thumbnail_url"
          :alt="manga.title"
          class="w-full max-w-xs h-auto rounded-lg object-cover"
        />
        <div v-else class="w-full max-w-xs h-48 bg-gray-200 dark:bg-gray-700 rounded-lg flex items-center justify-center text-gray-400">
          No image
        </div>
      </div>

      <!-- Manga Details -->
      <div class="flex-1 flex flex-col justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-2">{{ manga?.title }}</h1>
          <p class="text-sm text-gray-600 dark:text-gray-400 mb-2">by {{ manga?.author }}</p>
          <div class="flex flex-wrap gap-2 mb-4">
            <span
              v-for="tag in manga?.tags"
              :key="tag.name"
              class="bg-blue-100 text-blue-700 text-xs font-medium px-2 py-1 rounded-lg"
            >
              {{ tag.name }}
            </span>
          </div>
          <p class="text-gray-700 dark:text-gray-300">{{ manga?.description }}</p>
        </div>

        <div class="flex gap-4">
        <div class="flex items-center gap-1 text-gray-700 dark:text-gray-300 text-sm">
          <span class="material-icons text-base">visibility</span>
          {{ manga?.view_count }}
        </div>

        <!-- Bookmarks -->
        <div class="flex items-center gap-1 text-gray-700 dark:text-gray-300 text-sm">
          <span class="material-icons text-base">bookmark</span>
          {{ manga?.bookmark_count }}
        </div>
        </div>

        <!-- Bookmark Button -->
        <button
          @click="toggleBookmark"
          :class="isBookmarked ? 'bg-green-500 hover:bg-green-600' : 'bg-[#42b983] hover:bg-[#369c6e]'"
          class="mt-4 px-4 py-2 text-white rounded-lg font-semibold transition-colors w-full lg:w-auto hover:cursor-pointer"
        >
          {{ isBookmarked ? 'Bookmarked' : 'Bookmark' }}
        </button>
      </div>
    </div>

    <!-- Chapters List -->
    <div class="mt-8">
      <h2 class="text-xl font-bold text-gray-900 dark:text-gray-100 mb-4">Chapters</h2>
      <ul class="flex flex-col gap-2 max-h-[400px] overflow-y-auto">
        <li
          v-for="chapter in chapters"
          :key="chapter.id"
          class="p-4 rounded-lg shadow hover:shadow-lg bg-white dark:bg-gray-800 flex justify-between items-center transition"
        >
          <span class="text-gray-900 dark:text-gray-100">Chapter {{ chapter.number }}: {{ chapter.title || 'Untitled' }}</span>
            <div class="text-gray-500 text-xs">
                Updated: {{ formatDate(chapter.updated_at) }}
            </div>
          <button
            @click="$router.push({ name: 'ChapterReader', params: { mangaId: manga.id, chapterId: chapter.id } })"
            class="bg-[#42b983] hover:bg-[#369c6e] hover:cursor-pointer text-white px-3 py-1 rounded-lg text-sm"
            >
            Read
            </button>
        </li>
      </ul>
    </div>
  </div>
</template>

<style>
/* Scrollbar for chapters list */
ul::-webkit-scrollbar {
  width: 6px;
}
ul::-webkit-scrollbar-track {
  background: transparent;
}
ul::-webkit-scrollbar-thumb {
  background-color: rgba(66, 185, 131, 0.6);
  border-radius: 3px;
}
</style>
