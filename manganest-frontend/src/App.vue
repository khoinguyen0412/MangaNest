<script setup>
import { ref, onMounted, onBeforeUnmount, computed } from 'vue'
import { RouterView, RouterLink } from 'vue-router'

const isLoggedIn = ref(false)
const menuOpen = ref(false)
const isAdmin = ref(false)
const showDropdown = ref(false)

const userId = localStorage.getItem('user_id')
const username = ref(localStorage.getItem('username'))

const credentialsLink = computed(() => `/credentials/${userId}`)

// Check token and admin flag on mount
onMounted(() => {
  const token = localStorage.getItem('token')
  isLoggedIn.value = !!token
  isAdmin.value = localStorage.getItem('is_admin') === "true"

  document.addEventListener('click', handleClickOutside)
})

// Cleanup listener on unmount
onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

// Handle clicks outside the dropdown
function handleClickOutside(event) {
  const dropdown = document.querySelector('.dropdown-menu')
  const btn = document.querySelector('.dropdown-btn')
  if (dropdown && btn && !dropdown.contains(event.target) && !btn.contains(event.target)) {
    showDropdown.value = false
  }
}

// Logout function
function logout() {
  localStorage.removeItem('token')
  localStorage.removeItem('user_id')
  localStorage.removeItem('username')
  localStorage.removeItem('is_admin')
  isLoggedIn.value = false
  showDropdown.value = false
  menuOpen.value = false
  window.location.href = '/'
}
</script>

<template>
  <div>
    <nav class="navbar">
      <!-- Logo + Hamburger -->
      <div class="flex items-center justify-between w-full md:w-auto">
        <RouterLink to="/" class="text-xl font-bold">MangaNest</RouterLink>

        <!-- Hamburger Menu -->
        <div class="menu-toggle md:hidden" @click="menuOpen = !menuOpen">
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>

      <!-- Unified Navigation -->
      <div :class="['nav-links', { active: menuOpen }]">
        <RouterLink to="/" class="nav-link" @click="menuOpen = false">Home</RouterLink>
        <RouterLink to="/advanced-search" class="nav-link" @click="menuOpen = false">Advanced Search</RouterLink>
        <RouterLink to="/reading-history" class="nav-link" @click="menuOpen = false">History</RouterLink>

        <template v-if="isLoggedIn">
          <div class="relative inline-block">
            <button @click.stop="showDropdown = !showDropdown" class="nav-link dropdown-btn">
              Account
            </button>

            <div v-if="showDropdown" class="dropdown-menu">
              <a
                :href="`/profile/${username}`"
                class="dropdown-item"
                @click="showDropdown = false"
              >
                My Profile
              </a>
              <RouterLink
                v-if="isAdmin"
                to="/admin/dashboard"
                class="dropdown-item"
                @click="showDropdown = false"
              >
                Admin Dashboard
              </RouterLink>
              <RouterLink
                :to="credentialsLink"
                class="dropdown-item"
                @click="showDropdown = false"
              >
                My Credentials
              </RouterLink>
              <button @click="logout" class="dropdown-item">Logout</button>
            </div>
          </div>
        </template>

        <template v-else>
          <RouterLink to="/auth" class="nav-link" @click="menuOpen = false">Login</RouterLink>
        </template>
      </div>
    </nav>

    <RouterView />
  </div>
</template>

<style>
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #2c3e50;
  color: white;
  padding: 15px 30px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  flex-wrap: wrap;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 20px;
}

/* Navbar links */
.nav-link {
  color: white;
  text-decoration: none;
  padding: 8px 12px;
  border-radius: 4px;
  transition: background-color 0.2s ease;
}

.nav-link:hover {
  background-color: #ffffff33;
}

/* Dropdown */
.dropdown-menu {
  position: absolute;
  right: 0;
  margin-top: 8px;
  background: white;
  color: black;
  min-width: 160px;
  border-radius: 4px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.2);
  z-index: 999;
}

.dropdown-item {
  display: block;
  padding: 10px 12px;
  text-decoration: none;
  color: black;
  background: none;
  border: none;
  width: 100%;
  text-align: left;
}

.dropdown-item:hover {
  background-color: #f0f0f0;
  cursor: pointer;
}

/* Hamburger Menu */
.menu-toggle {
  display: none;
  flex-direction: column;
  cursor: pointer;
}

.menu-toggle span {
  background: white;
  height: 3px;
  width: 25px;
  margin: 4px 0;
  border-radius: 2px;
}

/* Responsive */
@media (max-width: 768px) {
  .menu-toggle {
    display: flex;
  }

  .nav-links {
    display: none;
    flex-direction: column;
    width: 100%;
    background-color: #2c3e50;
    padding: 10px 0;
  }

  .nav-links.active {
    display: flex;
  }

  .nav-link {
    text-align: center;
  }
}
</style>
