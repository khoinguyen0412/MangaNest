<template>
  <div class="max-w-md mx-auto mt-10 p-6 bg-white rounded shadow">
    <h2 class="text-2xl font-bold mb-4">Create New User</h2>
    <button
    @click="router.push('/admin/dashboard')"
    class="bg-gray-400 text-white px-4 py-2 rounded hover:bg-gray-500 hover:cursor-pointer">
        Back to Dashboard
    </button>

    <form @submit.prevent="createUser">
      <label class="block mb-2 mt-4">Username</label>
      <input v-model="form.username" type="text" class="w-full mb-3 p-2 border rounded" required />

      <label class="block mb-2">Email</label>
      <input v-model="form.email" type="email" class="w-full mb-3 p-2 border rounded" required />

      <label class="block mb-2">Password</label>
      <input v-model="form.password" type="password" class="w-full mb-3 p-2 border rounded" required />

      <label class="block mb-2">Age</label>
      <input v-model="form.userprofile.age" type="number" class="w-full mb-3 p-2 border rounded" />

      <label class="block mb-2">Gender</label>
      <select v-model="form.userprofile.gender" class="w-full mb-3 p-2 border rounded">
        <option value="">Select Gender</option>
        <option value="1">Male</option>
        <option value="2">Female</option>
        <option value="3">Other</option>
      </select>

      <label class="block mb-2">Nationality</label>
      <select v-model="form.userprofile.country" class="w-full mb-3 p-2 border rounded">
        <option value="">Select Country</option>
        <option v-for="c in nationalities" :key="c.name" :value="c.id">{{ c.name }}</option>
      </select>

      <button
        type="submit"
        class="bg-[#42b983] text-white px-4 py-2 rounded hover:bg-[#369c6e] hover:cursor-pointer"
      >
        Create User
      </button>
    </form>

    <p v-if="message" class="text-green-600 text-center mt-3">{{ message }}</p>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const form = ref({
  username: '',
  email: '',
  password: '',
  userprofile: {
    age: '',
    gender: '',
    country: ''
  }
})
const nationalities = ref([])
const message = ref('')

onMounted(async () => {
  try {
    const token = localStorage.getItem('token')
    const res = await axios.get('http://127.0.0.1:8000/api/countries/', {
      headers: { Authorization: `Token ${token}` }
    })
    nationalities.value = res.data
  } catch (err) {
    console.error(err)
  }
})

async function createUser() {
  try {
    const token = localStorage.getItem('token')
    const res = await axios.post(
      'http://127.0.0.1:8000/api/staff/create-user/',
      form.value,
      { headers: { Authorization: `Token ${token}` } }
    )
    message.value = 'User created successfully!'
    setTimeout(() => router.push('/admin/dashboard'), 1000)
  } catch (err) {
    console.error(err)
    message.value = 'Failed to create user.'
  }
}
</script>
