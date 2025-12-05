<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { RouterLink } from 'vue-router'

const popularManga = ref([])
const newManga = ref([
  { id: 101, title: 'Haikyu!!', author: 'Haruichi Furudate' },
  { id: 102, title: 'Vagabond', author: 'TakeHiko Inoue' },
  { id: 103, title: 'Love Is War', author: 'Aka Akasaka' },
])

onMounted(async () => {
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/manga/')
    popularManga.value = response.data
  } catch (error) {
    console.error('Error fetching manga:', error)
  }
})
</script>

<template>
  <link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">

  <div class="max-w-7xl mx-auto px-4 py-8">
    <div
      class="relative overflow-hidden rounded-2xl mb-8 bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-500 text-white shadow-lg"
    >
      <!-- Optional overlay pattern -->
      <div class="absolute inset-0 bg-black/20 backdrop-blur-sm"></div>

      <div class="relative z-10 text-center px-6 py-10 sm:px-10 sm:py-14">
        <h1 class="text-4xl font-extrabold mb-2 drop-shadow-md">
          Welcome to <span class="text-yellow-300">MangaNest!</span>
        </h1>
        <p class="text-lg text-blue-50 max-w-2xl mx-auto">
          Discover your favorite manga and keep track of your reading progress.
        </p>
      </div>
    </div>

    <div class="flex flex-col lg:flex-row gap-8">
      <!-- 🧭 Main Section: Latest Updated Manga -->
      <div class="flex-1">
        <h2 class="text-2xl font-bold mb-4">Popular Manga</h2>

        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
          <div
  v-for="manga in popularManga"
  :key="manga.id"
  class="manga-card p-4 rounded-2xl shadow-md hover:shadow-lg transition-all bg-white dark:bg-gray-800"
>
  <!-- Thumbnail -->
  <img
    v-if="manga.thumbnail_url"
    :src="manga.thumbnail_url"
    :alt="manga.title"
    class="w-full h-56 object-cover rounded-lg mb-3"
  />
  <div
    v-else
    class="w-full h-56 bg-gray-200 dark:bg-gray-700 rounded-lg mb-3 flex items-center justify-center text-gray-400 text-sm"
  >
    No image available
  </div>

  <!-- Title + Author -->
  <div class="mb-2">
    <RouterLink
      :to="`/manga/${manga.id}`"
      class="text-lg font-semibold text-gray-900 dark:text-gray-100 truncate hover:cursor-pointer hover:underline"
    >
      {{ manga.title }}
    </RouterLink>
    <p class="text-sm text-gray-600 dark:text-gray-400">
      by {{ manga.author }}
    </p>
  </div>

  <!-- Tags -->
  <div v-if="manga.tags && manga.tags.length" class="flex flex-wrap gap-2 mt-2">
    <span
      v-for="(tag, index) in manga.tags"
      :key="index"
      class="bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-100 text-xs font-medium px-2 py-1 rounded-lg"
    >
      {{ tag.name }}
    </span>
  </div>

  <!-- 📊 Stats Row (Views + Bookmarks) -->
  <div class="flex items-center justify-between mt-4 pt-3 border-t border-gray-200 dark:border-gray-700">
    
    <!-- Views -->
    <div class="flex items-center gap-1 text-gray-700 dark:text-gray-300 text-sm">
      <span class="material-icons text-base">visibility</span>
      {{ manga.view_count }}
    </div>

    <!-- Bookmarks -->
    <div class="flex items-center gap-1 text-gray-700 dark:text-gray-300 text-sm">
      <span class="material-icons text-base">bookmark</span>
      {{ manga.bookmark_count }}
    </div>

  </div>
</div>

        </div>
      </div>

      <aside
        class="lg:w-1/4 bg-gray-50 dark:bg-gray-900 rounded-2xl shadow-sm p-4 h-fit"
      >
        <h2 class="text-xl font-semibold mb-4 text-gray-800 dark:text-gray-100">
          Latest Updated Manga
        </h2>
        <ul>
          <li
            v-for="manga in newManga"
            :key="manga.id"
            class="py-2 border-b border-gray-200 dark:border-gray-700 last:border-none"
          >
            <strong class="text-gray-900 dark:text-gray-100">{{ manga.title }}</strong>
            <p class="text-sm text-gray-600 dark:text-gray-400">
              by {{ manga.author }}
            </p>
          </li>
        </ul>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.manga-card {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.manga-card:hover {
  transform: translateY(-4px);
}
</style>
