<!-- NotFound.vue -->
<template>
  <div class="flex flex-col items-center justify-center h-screen bg-gray-100 text-center">
    <h1 class="text-6xl font-bold text-red-500 mb-4">404</h1>
    <p class="text-xl mb-6">Oops! The page you’re looking for doesn’t exist.</p>
    <router-link to="/" class="px-6 py-3 bg-blue-600 text-white rounded hover:bg-blue-700">
      Go Back Home
    </router-link>
  </div>
</template>

<script setup>
</script>

<style scoped>
</style>
