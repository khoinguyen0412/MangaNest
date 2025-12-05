<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const users = ref([])
const error = ref('')

// Fetch users from API
const goToCreateUser = () => {
  router.push('/admin/create-user') // route for create user page
}

function editCredentials(userId) {
  // Pass the user ID to the credentials page
  router.push({ name: 'UserCredentials', params: { id: userId } })
}

const fetchUsers = async () => {
  try {
    const token = localStorage.getItem('token')
    const response = await axios.get('http://127.0.0.1:8000/api/staff/users/', {
      headers: {
        Authorization: `Token ${token}`
      }
    })
    users.value = response.data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Error fetching users'
  }
}

// Redirect to edit page
const viewUser = (id) => {
  router.push(`/user/${id}`)
}

// Delete user
const deleteUser = async (id) => {
  if (!confirm('Are you sure you want to delete this user?')) return
  try {
    const token = localStorage.getItem('token')
    await axios.delete(`http://127.0.0.1:8000/api/staff/user/${id}/delete`, {
      headers: {
        Authorization: `Token ${token}`
      }
    })
    // Remove from local list
    users.value = users.value.filter(u => u.id !== id)
  } catch (err) {
    alert('Error deleting user')
  }
}

onMounted(fetchUsers)
</script>

<template>
  <div class="p-6">
    <div class="flex justify-between items-center mb-4">
      <div>
      <h2 class="text-2xl font-bold mb-4">Admin Dashboard</h2>
      <p v-if="error" class="text-red-500">{{ error }}</p>
      </div>
      <button
            @click="goToCreateUser"
            class="bg-[#42b983] text-white px-4 py-2 rounded hover:bg-[#369c6e] hover:cursor-pointer"
          >
        Create User
      </button>
    </div>

    <table class="min-w-full bg-white shadow rounded">
      <thead>
        <tr>
          <th class="px-4 py-2">ID</th>
          <th class="px-4 py-2">Username</th>
          <th class="px-4 py-2">Email</th>
          <th class="px-4 py-2">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="user in users" :key="user.id" class="border-t text-center">
          <td class="px-4 py-2">{{ user.id }}</td>
          <td class="px-4 py-2">{{ user.username }}</td>
          <td class="px-4 py-2">{{ user.email }}</td>
          <td class="px-4 py-2">
            <button class="view-button" @click="viewUser(user.id)">View</button>
            <button class="edit-creds-button" @click="editCredentials(user.id)">Update Credentials</button>
            <button class="delete-button" @click="deleteUser(user.id)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
