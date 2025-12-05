<template>
  <div class="max-w-4xl mx-auto p-4">
    <h1 class="text-2xl font-bold mb-4">Advanced Manga Search</h1>

    <!-- Search form -->
    <form @submit.prevent="searchManga" class="flex flex-col sm:flex-row gap-4 mb-6">
      <!-- Manga title search -->
      <input
        v-model="searchTerm"
        type="text"
        placeholder="Search manga by name"
        class="border rounded px-3 py-2 flex-grow"
      />

      <!-- Tags multi-select -->
      <select v-model="selectedTags" multiple class="border rounded px-3 py-2 min-w-[200px]">
        <option v-for="tag in tags" :key="tag.id" :value="tag.name">{{ tag.name }}</option>
      </select>

      <button
        type="submit"
        class="bg-[#42b983] text-white px-4 py-2 rounded hover:bg-[#369c6e]"
      >
        Search
      </button>
    </form>

    <div v-if="loading">Loading...</div>

    <div v-else>
      <!-- Show search results if user searched -->
      <div v-if="hasSearched">
        <div v-if="mangaResults.length === 0" class="text-gray-500 mb-6">No manga found.</div>

        <ul v-else class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6 mb-8">
          <li v-for="manga in mangaResults" :key="manga.id" class="border rounded p-4 shadow">
            <img :src="manga.thumbnail_url" alt="" class="w-full h-40 object-cover rounded mb-2" />
            <a :href="`/manga/${manga.id}`" class="font-semibold text-lg">{{ manga.title }}</a>
            <p class="text-sm text-gray-600">by {{ manga.author }}</p>
            <div class="mt-2 flex flex-wrap gap-1">
              <span
                v-for="tag in manga.tags"
                :key="tag.id"
                class="bg-blue-100 text-blue-700 text-xs px-2 py-1 rounded"
              >
                {{ tag.name }}
              </span>
            </div>
          </li>
        </ul>
      </div>

      <!-- Always show recommendations -->
      <div>
        <h2 class="text-xl font-semibold mb-4">Recommended Manga</h2>
        <ul class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
          <li v-for="manga in recommendedManga" :key="manga.id" class="border rounded p-4 shadow">
            <img :src="manga.thumbnail_url" alt="" class="w-full h-40 object-cover rounded mb-2" />
            <a :href="`/manga/${manga.id}`" class="font-semibold text-lg">{{ manga.title }}</a>
            <p class="text-sm text-gray-600">by {{ manga.author }}</p>
            <div class="mt-2 flex flex-wrap gap-1">
              <span
                v-for="tag in manga.tags"
                :key="tag.id"
                class="bg-blue-100 text-blue-700 text-xs px-2 py-1 rounded"
              >
                {{ tag.name }}
              </span>
            </div>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const searchTerm = ref('')
const selectedTags = ref([])
const tags = ref([])

const mangaResults = ref([])
const recommendedManga = ref([])

const loading = ref(false)
const hasSearched = ref(false)

// Fetch tags for multi-select
async function fetchTags() {
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/tags/')
    tags.value = response.data
  } catch (error) {
    console.error('Failed to fetch tags:', error)
  }
}

// Fetch recommendations from backend with optional filters from search
async function fetchRecommendations() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (searchTerm.value.trim()) {
      params.append('search', searchTerm.value.trim())
    }
    selectedTags.value.forEach(tag => params.append('tags__name', tag))

    const token = localStorage.getItem('token') // or wherever you store the token

    const response = await axios.get(
      `http://127.0.0.1:8000/api/manga/recommendations/?${params.toString()}`,
      {
        headers: token ? { Authorization: `Token ${token}` } : {}
      }
    )
    recommendedManga.value = response.data
  } catch (error) {
    console.error('Failed to fetch recommendations:', error)
  }
  loading.value = false
}

// Search manga by user input
async function searchManga() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (searchTerm.value.trim()) {
      params.append('search', searchTerm.value.trim())
    }
    selectedTags.value.forEach(tag => params.append('tags__name', tag))

    const response = await axios.get(`http://127.0.0.1:8000/api/manga/?${params.toString()}`)
    mangaResults.value = response.data
    hasSearched.value = true

    // Update recommendations based on search
    await fetchRecommendations()
  } catch (error) {
    console.error('Search failed:', error)
    mangaResults.value = []
  }
  loading.value = false
}

onMounted(() => {
  fetchTags()
  fetchRecommendations()
})
</script>
