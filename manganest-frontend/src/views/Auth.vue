<script setup>
import { ref } from 'vue'
import axios from 'axios'

const isLogin = ref(true)

function toggleAuth() {
  isLogin.value = !isLogin.value
  message.value = ''
}

const username = ref('')
const email = ref('')
const password = ref('')
const message = ref('')

const handleSubmit = async () => {
  if (isLogin.value) {
    // LOGIN
    try {
      const response = await axios.post('http://127.0.0.1:8000/api/login/', {
        email: email.value,
        password: password.value
      })

      localStorage.setItem('token', response.data.token)
      localStorage.setItem('user_id', response.data.user_id)
      localStorage.setItem('username', response.data.username)
      localStorage.setItem('is_admin', response.data.is_admin)

      message.value = '✅ Login successful!'
      email.value = ''
      password.value = ''
      setTimeout(() => (window.location.href = '/'), 1000)
    } catch (error) {
      message.value = message.value = error.response?.data?.message
        || '⚠️ Error connecting to server.'
    }
  } else {
    // SIGNUP
    try {
      const response = await axios.post('http://127.0.0.1:8000/api/signup/', {
        username: username.value,
        email: email.value,
        password: password.value
      })

      message.value = '✅ Sign up successful! You can now log in.'
      username.value = ''
      email.value = ''
      password.value = ''
      isLogin.value = true
    } catch (error) {
      message.value = error.response
        ? JSON.stringify(error.response.data)
        : '⚠️ Error connecting to server.'
    }
  }
}
</script>

<template>
  <div
    class="flex items-center justify-center min-h-screen bg-gradient-to-b from-blue-500 via-indigo-500 to-purple-500 px-4"
  >
    <div
      class="w-full max-w-md bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-8 sm:p-10"
    >
      <h2
        class="text-2xl sm:text-3xl font-bold text-center mb-6 text-gray-900 dark:text-white"
      >
        {{ isLogin ? 'Login to MangaNest' : 'Create Your Account' }}
      </h2>

      <form @submit.prevent="handleSubmit" class="flex flex-col gap-4">
        <input
          type="email"
          placeholder="Email"
          v-model="email"
          required
          class="w-full px-4 py-3 rounded-lg border border-gray-300 dark:border-gray-700
                 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-white
                 focus:outline-none focus:ring-2 focus:ring-[#42b983]"
        />

        <input
          type="password"
          placeholder="Password"
          v-model="password"
          required
          class="w-full px-4 py-3 rounded-lg border border-gray-300 dark:border-gray-700
                 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-white
                 focus:outline-none focus:ring-2 focus:ring-[#42b983]"
        />

        <input
          v-if="!isLogin"
          type="text"
          placeholder="Username"
          v-model="username"
          required
          class="w-full px-4 py-3 rounded-lg border border-gray-300 dark:border-gray-700
                 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-white
                 focus:outline-none focus:ring-2 focus:ring-[#42b983]"
        />

        <button
          type="submit"
          class="w-full bg-[#42b983] hover:bg-[#369f6d] hover:cursor-pointer text-white font-semibold py-3 rounded-lg transition"
        >
          {{ isLogin ? 'Login' : 'Sign Up' }}
        </button>
      </form>

      <p
        v-if="message"
        class="mt-4 text-center text-sm text-gray-700 dark:text-gray-300"
        v-html="message"
      ></p>

      <p
        class="mt-6 text-center text-gray-700 dark:text-gray-300 text-sm sm:text-base"
      >
        {{ isLogin ? "Don't have an account?" : "Already have an account?" }}
        <span
          @click="toggleAuth"
          class="text-[#42b983] cursor-pointer font-semibold hover:underline"
        >
          {{ isLogin ? 'Sign Up' : 'Login' }}
        </span>
      </p>
    </div>
  </div>
</template>
