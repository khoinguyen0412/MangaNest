<script setup>
import { ref, onMounted, watch } from 'vue'
import axios from 'axios'
import { useRoute } from 'vue-router'

const route = useRoute()
const userId = ref(route.params.id || parseInt(localStorage.getItem('user_id'))) // use logged-in if no param
const form = ref({ username: '', email: '', password: '' })
const message = ref('')
const isAdmin = localStorage.getItem('is_admin') === 'true'

async function fetchUser() {
  try {
    const token = localStorage.getItem('token')
    const response = await axios.get(`http://127.0.0.1:8000/api/user/${userId.value}/`, {
      headers: { Authorization: `Token ${token}` }
    })
    const data = response.data
    form.value.username = data.username
    form.value.email = data.email
  } catch (err) {
    console.error(err)
  }
}

// Fetch user on mount
onMounted(fetchUser)

// Watch route param to refetch if admin navigates to another user
watch(() => route.params.id, (newId) => {
  if (newId) {
    userId.value = newId
    fetchUser()
  }
})

async function updateCredentials() {
  try {
    const token = localStorage.getItem('token')
    const payload = { username: form.value.username, email: form.value.email }
    if (form.value.password) payload.password = form.value.password

    const response = await axios.put(
      `http://127.0.0.1:8000/api/user/${userId.value}/`,
      payload,
      { headers: { Authorization: `Token ${token}` } }
    )

    form.value.password = ''
    message.value = 'Credentials updated successfully!'
  } catch (err) {
    console.error(err)
    message.value = 'Failed to update credentials.'
  }
}
</script>

<template>
  <div class="max-w-md mx-auto mt-10 bg-white shadow-md rounded p-6">
     <h2 class="text-2xl font-bold mb-4">
      {{ isAdmin && route.params.id ? 'Edit User Credentials' : 'My Credentials' }}
    </h2>

    <form @submit.prevent="updateCredentials">
      <label class="block mb-2">Username</label>
      <input v-model="form.username" type="text" class="w-full mb-3 p-2 border rounded" required />

      <label class="block mb-2">Email</label>
      <input v-model="form.email" type="email" class="w-full mb-3 p-2 border rounded" required />

      <label class="block mb-2">New Password (leave blank to keep current)</label>
      <input v-model="form.password" type="password" class="w-full mb-3 p-2 border rounded" />

      <button type="submit" class="bg-[#42b983] text-white px-4 py-2 rounded hover:bg-[#369c6e] hover:cursor-pointer">
        Save
      </button>
    </form>

    <p v-if="message" class="text-green-600 mt-3">{{ message }}</p>
  </div>
</template>
