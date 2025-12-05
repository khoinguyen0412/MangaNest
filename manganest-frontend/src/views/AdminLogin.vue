<template>
  <div class="auth-container max-w-md mx-auto mt-10 p-6 shadow rounded-lg">
    <h2 class="auth-title">Admin Login</h2>

    <form @submit.prevent="loginAdmin" class="auth-card">
      <input v-model="email" type="email" placeholder="Email" class="auth-input" required />
      <input v-model="password" type="password" placeholder="Password" class="auth-input" required />

      <button type="submit" class="auth-button">Login</button>

      <p v-if="error" class="auth-error">{{ error }}</p>
    </form>
  </div>
</template>


<script setup>
import axios from 'axios'

import { ref } from 'vue'

const email = ref('')
const password = ref('')
const error = ref('')

async function loginAdmin() {
  try {
    const response = await axios.post('http://127.0.0.1:8000/api/staff/login/', {
      email: email.value,
      password: password.value
    })
    localStorage.setItem('token', response.data.token)
    localStorage.setItem('is_admin', response.data.is_admin)
    localStorage.setItem('user_id', response.data.user_id)

    window.location.href = '/admin/dashboard'
  } catch (err) {
    error.value = err.response?.data?.error || 'Login failed'
  }
}
</script>

