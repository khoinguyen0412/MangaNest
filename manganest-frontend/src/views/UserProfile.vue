<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()

const loggedInUserId = localStorage.getItem('user_id')
const token = localStorage.getItem('token')

const latestReading = ref([]);
const username = route.params.username // username from route
const user = ref({ userprofile: {} })
const form = ref({})
const isEditing = ref(false)
const isOwnProfile = ref(false)
const isAdmin = ref(localStorage.getItem('is_admin') === "true")
const nationalities = ref([])
const message = ref('')
const bookmarkedManga = ref([])

 const loadLatest = async () => {
      const res = await axios.get(
        `http://127.0.0.1:8000/api/reading-history/latest/?username=${username}`
      );
      latestReading.value = res.data;
      console.log(latestReading.value);
    };

onMounted(async () => {
  try {
    // Fetch user by username
    const response = await axios.get(`http://127.0.0.1:8000/api/user/${username}/`, {
      headers: token ? { Authorization: `Token ${token}` } : undefined
    })
    user.value = response.data
    isOwnProfile.value = (loggedInUserId == user.value.id)

    // Populate form only if viewing own profile
    if (isOwnProfile.value) {
      form.value = {
        username: user.value.username,
        age: user.value.userprofile?.age ?? '',
        gender: user.value.userprofile?.gender ?? '',
        country: user.value.userprofile?.country ?? ''
      }
    }
  } catch (err) {
    console.error('Failed to fetch user:', err)
  }
  
  try {
    // Fetch the user by username to get their ID
    const userRes = await axios.get(`http://127.0.0.1:8000/api/user/${username}`, {
      headers: token ? { Authorization: `Token ${token}` } : undefined
    })
    const userId = userRes.data.id
    // Fetch bookmarks for this user
    const res = await axios.get(`http://127.0.0.1:8000/api/bookmarks/?user=${userId}`, {
      headers: token ? { Authorization: `Token ${token}` } : undefined
    })
    bookmarkedManga.value = res.data // array of manga
  } catch (err) {
    console.error('Failed to fetch bookmarked manga:', err)
  }

loadLatest();

  // Fetch countries
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/countries/')
    nationalities.value = response.data
  } catch (err) {
    console.error('Failed to fetch countries', err)
  }
})


async function updateUser() {
  if (!token || !isOwnProfile.value) return
  try {
    const payload = {
      username: form.value.username,
      userprofile: {
        age: form.value.age,
        gender: form.value.gender,
        country: form.value.country
      }
    }
    const response = await axios.put(
      `http://127.0.0.1:8000/api/user/${user.value.username}/`,
      payload,
      { headers: { Authorization: `Token ${token}` } }
    )
    user.value = response.data
    message.value = '✅ User updated successfully!'
    isEditing.value = false
  } catch (err) {
    console.error(err)
    message.value = '❌ Failed to update user.'
  }
}

function cancelEdit() {
  isEditing.value = false
  form.value = { ...user.value }
}

</script>

<template>
  <div class="flex flex-col items-center mt-10 px-4 text-gray-900 dark:text-gray-100">

    <div class="flex flex-col md:flex-row w-full max-w-6xl gap-6">

      <!-- USER DETAILS -->
      <div class="bg-white dark:bg-gray-800 shadow-lg rounded-2xl p-6 w-full md:w-1/2 border border-gray-200 dark:border-gray-700">
        <h2 class="text-3xl font-bold mb-6 text-center text-[#42b983]">User Profile</h2>

        <!-- VIEW MODE -->
        <div v-if="!isEditing" class="space-y-4">
          <div><span class="font-semibold">Username:</span> {{ user.username }}</div>
          <div><span class="font-semibold">Age:</span> {{ user.userprofile?.age ?? 'N/A' }}</div>
          <div><span class="font-semibold">Gender:</span> {{ user.userprofile?.gender_name ?? 'N/A' }}</div>
          <div><span class="font-semibold">Nationality:</span> {{ user.userprofile?.country_name ?? 'N/A' }}</div>

          <div class="flex flex-wrap justify-center sm:justify-between gap-3 mt-6">
            <button
              v-if="isOwnProfile"
              @click="isEditing = true"
              class="bg-[#42b983] text-white px-5 py-2 rounded-lg hover:bg-[#369c6e] transition"
            >
              ✏️ Edit Profile
            </button>

            <button
              v-if="isAdmin"
              @click="router.push('/admin/dashboard')"
              class="bg-gray-500 text-white px-5 py-2 rounded-lg hover:bg-gray-600 transition"
            >
              🧭 Admin Dashboard
            </button>
          </div>
        </div>

        <!-- EDIT MODE -->
        <div v-else>
          <form @submit.prevent="updateUser" class="space-y-4">

            <div>
              <label class="block text-sm font-medium mb-1">Username</label>
              <input v-model="form.username" type="text"
                class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-gray-50 dark:bg-gray-700 focus:ring-2 focus:ring-[#42b983]" />
            </div>

            <div>
              <label class="block text-sm font-medium mb-1">Age</label>
              <input v-model="form.age" type="number"
                class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-gray-50 dark:bg-gray-700 focus:ring-2 focus:ring-[#42b983]" />
            </div>

            <div>
              <label class="block text-sm font-medium mb-1">Gender</label>
              <select v-model="form.gender"
                class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-gray-50 dark:bg-gray-700 focus:ring-2 focus:ring-[#42b983]">
                <option value="">Select Gender</option>
                <option value="1">Male</option>
                <option value="2">Female</option>
                <option value="3">Other</option>
              </select>
            </div>

            <div>
              <label class="block text-sm font-medium mb-1">Nationality</label>
              <select v-model="form.country"
                class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-gray-50 dark:bg-gray-700 focus:ring-2 focus:ring-[#42b983]">
                <option value="">Select nationality</option>
                <option v-for="country in nationalities" :key="country.id" :value="country.id">{{ country.name }}</option>
              </select>
            </div>

            <div class="flex justify-between mt-6">
              <button type="submit" class="bg-[#42b983] text-white px-5 py-2 rounded-lg hover:bg-[#369c6e] transition">
                💾 Save
              </button>
              <button type="button" @click="cancelEdit" class="bg-gray-500 text-white px-5 py-2 rounded-lg hover:bg-gray-600 transition">
                ✖ Cancel
              </button>
            </div>
          </form>
        </div>

        <p v-if="message"
          class="text-center mt-4 font-semibold"
          :class="message.includes('successfully') ? 'text-green-500' : 'text-red-500'">
          {{ message }}
        </p>
      </div>
      


      <!-- RIGHT SIDEBAR CONTENT -->
      <div class="flex flex-col w-full md:w-1/2 gap-6">

        <!-- BOOKMARKED MANGA -->
        <div class="bg-white dark:bg-gray-800 shadow-lg rounded-2xl p-6 border border-gray-200 dark:border-gray-700">
          <h3 class="text-xl font-semibold text-[#42b983] mb-4">📘 Bookmarked Manga</h3>

          <div v-if="bookmarkedManga.length === 0" class="text-gray-500 dark:text-gray-400 italic text-center">
            No bookmarked manga yet.
          </div>

          <ul v-else class="grid grid-cols-2 md:grid-cols-3 gap-4">
            <li v-for="manga in bookmarkedManga" :key="manga.id"
              class="bg-gray-100 dark:bg-gray-700 rounded-lg p-2 flex flex-col items-center shadow-sm">
              <img :src="manga.manga_thumbnail" class="w-full h-32 object-cover rounded-md mb-2" />
              <a :href="`/manga/${manga.manga}`"
                class="text-sm font-semibold text-center hover:text-[#42b983] transition">
                {{ manga.manga_title }}
              </a>
            </li>
          </ul>
        </div>


        <!-- LATEST READING -->
        <div class="bg-white dark:bg-gray-800 shadow-lg rounded-2xl p-6 border border-gray-200 dark:border-gray-700">
          <h3 class="text-xl font-semibold text-[#42b983] mb-4">📖 Recently Reading</h3>

          <div v-if="latestReading.length === 0" class="text-gray-500 dark:text-gray-400 italic text-center">
            No recent reading activity.
          </div>

          <ul v-else class="grid grid-cols-2 md:grid-cols-3 gap-4">
            <li v-for="item in latestReading" :key="item.id"
              class="bg-gray-100 dark:bg-gray-700 rounded-lg p-2 flex flex-col items-center shadow-sm">
              <img :src="item.manga_thumbnail" class="w-full h-32 object-cover rounded-md mb-2" />

              <a :href="`/manga/${item.manga}`"
                class="text-sm font-semibold text-center hover:text-[#42b983] transition">
                {{ item.manga_title }}
              </a>

              <p class="text-xs text-gray-500 dark:text-gray-300">Chapter {{ item.chapter_number }}</p>
            </li>
          </ul>
        </div>

      </div>
    </div>
  </div>
</template>
