<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const id = route.params.id
const nationalities = ref([])
const user = ref({ nationality: '' })
const form = ref({})
const isEditing = ref(false)
const isAdmin = ref(localStorage.getItem('is_admin') == "true")
const message = ref('')

onMounted(async () => {
  try {
    const token = localStorage.getItem('token')
    const response = await axios.get(`http://127.0.0.1:8000/api/user/${id}/`, {
      headers: {
        Authorization: `Token ${token}`,
      },
    })
    const data = response.data
    user.value = data
    form.value = {
      username: data.username,
      // email: data.email,
      age: data.userprofile?.age ?? '',
      gender: data.userprofile?.gender ?? '',
      country: data.userprofile?.country ?? ''
    }
    
  } catch (error) {
    console.error(error)

  }
    try {
    const response = await axios.get('http://127.0.0.1:8000/api/countries/')
    nationalities.value = response.data
  } catch (err) {
    console.error('Failed to fetch countries', err)
  }

})

async function updateUser() {
 try {
    const token = localStorage.getItem('token')
    // Construct data in the format Django expects
    const payload = {
      username: form.value.username,
      email: form.value.email,
      userprofile: {
        age: form.value.age,
        gender: form.value.gender,
        country: form.value.country, // country is stored as ID in backend
      },
    }

    const response = await axios.put(
      `http://127.0.0.1:8000/api/user/${id}/`,
      payload,
      {
        headers: {
          Authorization: `Token ${token}`,
        },
      }
    )

    user.value = response.data
    message.value = 'User updated successfully!'
    isEditing.value = false
  } catch (error) {
    console.error(error)
    message.value = 'Failed to update user.'
  }
}

function cancelEdit() {
  isEditing.value = false
  form.value = { ...user.value }
}
</script>


<template>
  <div class="flex flex-col items-center mt-10">
    <div class="bg-white shadow-md rounded p-6 w-full max-w-md">
      <h2 class="text-2xl font-bold mb-4 text-center">User Details</h2>

      <!-- View Mode -->
      <div v-if="!isEditing">
        <p class="mt-4"><strong>Username:</strong> {{ user.username }}</p>
        <!-- <p class="mt-4"><strong>Email:</strong> {{ user.email }}</p> -->
        <p class="mt-4"><strong>Age:</strong> {{ user.userprofile?.age ?? 'N/A' }}</p>
        <p class="mt-4"><strong>Gender:</strong> {{ user.userprofile?.gender_name ?? 'N/A' }}</p>
        <p class="mt-4"><strong>Nationality:</strong> {{ user.userprofile?.country_name ?? 'N/A' }}</p>

        <div class="flex justify-between mt-6">
          <button
            @click="isEditing = true"
            class="bg-[#42b983] text-white px-4 py-2 rounded hover:bg-[#369c6e] hover:cursor-pointer"
          >
            Edit
          </button>

          <!-- Show Back to Dashboard if Admin -->
          <button
            v-if="isAdmin"
            @click="router.push('/admin/dashboard')"
            class="bg-gray-400 text-white px-4 py-2 rounded hover:bg-gray-500 hover:cursor-pointer"
          >
            Back to Dashboard
          </button>
        </div>
      </div>

      <!-- Edit Mode -->
      <div v-else>
        <form @submit.prevent="updateUser">
          <label class="block mb-2">Username</label>
          <input
            v-model="form.username"
            type="text"
            class="w-full mb-3 p-2 border rounded"
          />

          <!-- <label class="block mb-2">Email</label>
          <input
            v-model="form.email"
            type="email"
            class="w-full mb-3 p-2 border rounded"
          /> -->

          <label class="block mb-2">Age</label>
          <input
            v-model="form.age"
            type="number"
            class="w-full mb-3 p-2 border rounded"
          />

          <label class="block mb-2">Gender</label>
          <select
            v-model="form.gender"
            class="w-full mb-3 p-2 border rounded"
          >
              <option value="">Select Gender</option>
              <option value="1">Male</option>
              <option value="2">Female</option>
              <option value="3">Other</option>
          </select>

          <label class="block mb-2">Nationality</label>
          <select v-model="form.country" class="w-full mb-3 p-2 border rounded">
              <option value="">Select nationality</option>
              <option v-for="country in nationalities" :key="country.name" :value="country.id">
                {{ country.name }}
              </option>
          </select>

          <div class="flex justify-between mt-4">
            <button
              type="submit"
              class="bg-[#42b983] text-white px-4 py-2 rounded hover:bg-[#369c6e] hover:cursor-pointer"
            >
              Save
            </button>
            <button
              type="button"
              @click="cancelEdit"
              class="bg-gray-400 text-white px-4 py-2 rounded hover:bg-gray-500 hover:cursor-pointer"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>

      <p v-if="message" class="text-green-600 text-center mt-3">{{ message }}</p>
    </div>
  </div>
</template>


