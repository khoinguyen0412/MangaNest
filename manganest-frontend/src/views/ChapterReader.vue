<template>
  <div class="bg-gray-100 dark:bg-gray-900 min-h-screen flex flex-col items-center px-4 py-6">
    <!-- Header Navigation -->
    <div class="w-full max-w-3xl mb-4 flex justify-start">
        <button
            @click="goToMangaDetail"
            class="bg-gray-400 hover:bg-gray-500 text-white px-4 py-2 rounded-lg"
        >
            ← Back to Manga
        </button>
        </div>

<!-- Prev / Dropdown / Next row -->
    <div class="w-full max-w-3xl flex flex-col sm:flex-row justify-between items-center mb-6 gap-3">
        <button
            @click="goToPrevChapter"
            :disabled="!prevChapter"
            class="bg-[#42b983] text-white px-4 py-2 rounded-lg disabled:opacity-50 w-full sm:w-auto"
        >
            ⬅ Prev
        </button>

        <select
            v-model="selectedChapterId"
            @change="goToChapter"
            class="px-4 py-2 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border border-gray-300 dark:border-gray-700 w-full sm:w-auto"
        >
            <option
            v-for="chapter in allChapters"
            :key="chapter.id"
            :value="chapter.id"
            >
            Chapter {{ chapter.number }} - {{ chapter.title || 'Untitled' }}
            </option>
        </select>

        <button
            @click="goToNextChapter"
            :disabled="!nextChapter"
            class="bg-[#42b983] text-white px-4 py-2 rounded-lg disabled:opacity-50 w-full sm:w-auto"
        >
            Next ➡
        </button>
    </div>

    <!-- Chapter Title -->
    <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-4 text-center">
      Chapter {{ chapter?.number }} - {{ chapter?.title }}
    </h2>

    <!-- Manga Pages -->
    <div v-if="chapter?.pages?.length" class="flex flex-col items-center gap-4 mb-8">
      <transition-group name="fade" tag="div" class="flex flex-col items-center gap-4">
        <img
          v-for="page in chapter.pages"
          :key="page.id"
          :src="page.image_url"
          :alt="`Page ${page.page_number}`"
          class="max-w-full md:max-w-3xl rounded shadow opacity-0 transition-opacity duration-700"
          loading="lazy"
          @load="fadeIn($event)"
        />
      </transition-group>
    </div>

    <div v-else class="text-gray-500">Loading pages...</div>

    <!-- Bottom Navigation -->
    <div class="w-full max-w-3xl flex flex-col sm:flex-row justify-between items-center mt-6 mb-12 gap-3">
      <button
        @click="goToPrevChapter"
        :disabled="!prevChapter"
        class="bg-[#42b983] text-white px-4 py-2 rounded-lg disabled:opacity-50 w-full sm:w-auto"
      >
        ⬅ Prev
      </button>

      <select
        v-model="selectedChapterId"
        @change="goToChapter"
        class="px-4 py-2 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border border-gray-300 dark:border-gray-700 w-full sm:w-auto"
      >
        <option
          v-for="chapter in allChapters"
          :key="chapter.id"
          :value="chapter.id"
        >
          Chapter {{ chapter.number }} - {{ chapter.title || 'Untitled' }}
        </option>
      </select>

      <button
        @click="goToNextChapter"
        :disabled="!nextChapter"
        class="bg-[#42b983] text-white px-4 py-2 rounded-lg disabled:opacity-50 w-full sm:w-auto"
      >
        Next ➡
      </button>
    </div>

    <!-- Comment Section -->
    <div class="w-full max-w-3xl bg-white dark:bg-gray-800 p-6 rounded-lg shadow mt-6">
    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
        Comments
      </h3>

      <!-- Post new comment -->
      <div class="flex flex-col sm:flex-row gap-3 mb-4">
        <input
          v-model="newComment"
          type="text"
          placeholder="Write a comment..."
          class="flex-1 px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-gray-100"
        />
        <button
          @click="postComment"
          class="bg-[#42b983] hover:bg-[#369c6e] text-white px-4 py-2 rounded-lg"
          :disabled="posting"
        >
          Post
        </button>
      </div>

      <!-- Comments list -->
      <div class="flex flex-col gap-3">

        <div
          v-for="comment in comments"
          :key="comment.id"
          class="p-3 rounded-lg bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-gray-100"
        >
          <!-- Header -->
          <div class="flex justify-between items-center">
            <a
              :href="`/profile/${comment.username}`"
              class="font-semibold text-sm text-gray-600 dark:text-gray-400 hover:cursor-pointer"
            >
              {{ comment.username }} - {{ formatDate(comment.created_at) }}
            </a>

            <div class="flex gap-3 items-center">

              <!-- Like / Dislike -->
              <button @click="likeComment(comment.id)" class="text-sm">
                👍 {{ comment.likes_count }}
              </button>

              <button @click="dislikeComment(comment.id)" class="text-sm">
                👎 {{ comment.dislikes_count }}
              </button>

              <!-- Edit / Delete -->
              <button
                v-if="isOwnComment(comment)"
                @click="startEditing(comment)"
                class="text-blue-500 hover:underline text-sm"
              >
                Edit
              </button>

              <button
                v-if="isOwnComment(comment)"
                @click="deleteComment(comment.id)"
                class="text-red-500 hover:underline text-sm"
              >
                Delete
              </button>
            </div>
          </div>

          <!-- Edit Mode -->
          <div v-if="editingCommentId === comment.id" class="mt-2">
            <input
              v-model="editedContent"
              type="text"
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-gray-100 dark:bg-gray-800"
            />

            <div class="mt-2 flex gap-2">
              <button @click="saveEdit(comment.id)" class="bg-blue-500 text-white px-3 py-1 rounded-lg hover:bg-blue-600">
                Save
              </button>

              <button @click="cancelEdit" class="bg-gray-400 text-white px-3 py-1 rounded-lg hover:bg-gray-500">
                Cancel
              </button>
            </div>
          </div>

          <!-- Normal Content -->
          <p v-else class="mt-1">{{ comment.content }}</p>

<!-- Reply Button -->
<button
  @click="comment.showReplyInput = !comment.showReplyInput"
  class="mt-2 text-blue-400 hover:underline text-sm"
>
  {{ comment.showReplyInput ? "Cancel" : "Reply" }}
</button>

<!-- Reply Input -->
<div v-if="comment.showReplyInput" class="mt-2 flex gap-2">
  <input
    v-model="comment.replyText"
    placeholder="Write a reply..."
    class="w-full px-2 py-1 rounded-lg border dark:border-gray-600 bg-gray-100 dark:bg-gray-800"
  />
  <button @click="submitReply(comment)" class="bg-green-500 text-white px-3 py-1 rounded-lg">
    Send
  </button>
</div>

<!-- View / Hide Replies -->
<div v-if="comment.replies_count > 0" class="mt-2">
  <button
    @click="toggleReplies(comment)"
    class="text-sm text-blue-400 hover:underline"
  >
    {{ comment.showReplies ? "Hide replies ↑" : `View ${comment.replies_count} replies →` }}
  </button>
</div>

<!-- Replies List (1 level only) -->
<div v-if="comment.showReplies" class="ml-6 border-l pl-3 mt-2">

  <div
    v-for="reply in comment.replies"
    :key="reply.id"
    class="p-3 rounded-lg bg-gray-100 dark:bg-gray-600 text-gray-900 dark:text-gray-100 mb-2"
  >
    <div class="flex justify-between items-center">
      <a
        :href="`/profile/${reply.username}`"
        class="font-semibold text-sm text-gray-600 dark:text-gray-400 hover:cursor-pointer"
      >
        {{ reply.username }} - {{ formatDate(reply.created_at) }}
      </a>

      <div class="flex gap-2">
        <button
          v-if="isOwnComment(reply)"
          @click="startEditing(reply)"
          class="text-blue-500 hover:underline text-sm"
        >
          Edit
        </button>
        <button
          v-if="isOwnComment(reply)"
          @click="deleteReplies(reply.id, comment)"
          class="text-red-500 hover:underline text-sm"
        >
          Delete
        </button>

      </div>
    </div>

    <!-- Editing reply -->
    <div v-if="editingCommentId === reply.id" class="mt-2">
      <input
        v-model="editedContent"
        type="text"
        class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-gray-100 dark:bg-gray-800"
      />
      <div class="mt-2 flex gap-2">
        <button
          @click="saveReplyEdit(reply.id,comment)"
          class="bg-blue-500 text-white px-3 py-1 rounded-lg hover:bg-blue-600"
        >
          Save
        </button>
        <button
          @click="cancelEdit"
          class="bg-gray-400 text-white px-3 py-1 rounded-lg hover:bg-gray-500"
        >
          Cancel
        </button>
      </div>
    </div>

    <!-- Reply text -->
    <p v-else class="mt-1">{{ reply.content }}</p>

    <!-- Likes / Dislikes -->
    <div class="flex items-center gap-3 mt-1 text-sm">
      <button @click="likeComment(reply.id)" class="hover:text-green-600">
        👍 {{ reply.likes_count }}
      </button>

      <button @click="dislikeComment(reply.id)" class="hover:text-red-600">
        👎 {{ reply.dislikes_count }}
      </button>
    </div>

      </div>
      </div>

      </div>

      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import axios from "axios"

const route = useRoute()
const router = useRouter()

// --- Reactive state ---
const chapter = ref(null)
const allChapters = ref([])
const selectedChapterId = ref(null)
const prevChapter = ref(null)
const nextChapter = ref(null)
const comments = ref([])
const newComment = ref("")
const posting = ref(false)
const editingCommentId = ref(null)
const editedContent = ref("")

const token = localStorage.getItem('token')
const userId = Number(localStorage.getItem('user_id'))

// --- Helper functions ---
function formatDate(dateStr) {
  const date = new Date(dateStr)
  return date.toLocaleDateString() 
}

const submitReply = async (parent) => {
  if (!parent.replyText || !token) return;

  try {
    await axios.post(
      "http://127.0.0.1:8000/api/comments/",
      {
        content: parent.replyText,
        parent: parent.id,
      },
      { headers: { Authorization: `Token ${token}` } }
    );

    parent.replyText = "";
    parent.showReplyInput = false;

    // Refresh replies explicitly after posting a new reply
    await fetchReplies(parent);

  } catch (error) {
    console.error("Failed to submit reply:", error);
  }
};

const deleteReplies = async (commentId, parent) => {
  if (!token) return;
  try {
    await axios.delete(`http://127.0.0.1:8000/api/comments/${commentId}/`, {
      headers: { Authorization: `Token ${token}` }
    });
    // Refresh replies of the parent comment (pass the parent comment object)
    await fetchReplies(parent);
  } catch (error) {
    console.error('Failed to delete replies', error);
  }
};


const fetchReplies = async (comment) => {
  try {
    const res = await axios.get(
      `http://127.0.0.1:8000/api/comments/?parent=${comment.id}`
    );
    comment.replies = res.data;
    comment.showReplies = true;
  } catch (error) {
    console.error("Failed to fetch replies:", error);
  }
};

const saveReplyEdit = async (commentId,parent) => {
  if (!token) return
  try {
    const response = await axios.patch(
      `http://127.0.0.1:8000/api/comments/${commentId}/`,
      { content: editedContent.value },
      { headers: { Authorization: `Token ${token}` } }
    )
    await fetchReplies(parent);
    cancelEdit()
  } catch (error) {
    console.error("Failed to edit comment:", error)
  }
}

// Toggle replies on button click
const toggleReplies = (comment) => {
  if (comment.showReplies) {
    comment.showReplies = false; // just hide
  } else {
    fetchReplies(comment); // fetch and show
  }
};

const isOwnComment = (comment) => comment.user === userId

const addView = async (mangaId) => {
  try {
    await axios.post(`http://127.0.0.1:8000/api/manga/${mangaId}/add_view/`);
  } catch (err) {
    console.error("Failed to count view:", err);
  }
};

// --- Chapter navigation ---
const loadChapter = async (chapterId) => {
  const mangaId = route.params.mangaId
  try {
    const [chapterRes, mangaRes] = await Promise.all([
      axios.get(`http://127.0.0.1:8000/api/chapters/${chapterId}/`),
      axios.get(`http://127.0.0.1:8000/api/manga/${mangaId}/`)
    ])

    chapter.value = chapterRes.data
    allChapters.value = mangaRes.data.chapters || []
    selectedChapterId.value = chapterId

    const index = allChapters.value.findIndex(c => c.id === chapterId)
    prevChapter.value = allChapters.value[index - 1] || null
    nextChapter.value = allChapters.value[index + 1] || null

    window.scrollTo({ top: 0, behavior: "smooth" })
    fetchComments()

    // ✅ Record reading history here
    if (token) {
      try {
        await axios.post(
          'http://127.0.0.1:8000/api/reading-history/mark_read/',
          { manga: mangaId, chapter: chapterId },
          { headers: { Authorization: `Token ${token}` } }
        )
      } catch (err) {
        console.error("Failed to record reading history:", err)
      }
    }
  } catch (error) {
    console.error('Failed to load chapter:', error)
  }
}

// --- Comments ---
const fetchComments = async () => {
  try {
    const response = await axios.get(`http://127.0.0.1:8000/api/comments/?chapter=${route.params.chapterId}`)
    comments.value = response.data
  } catch (error) {
    console.error('Failed to fetch comments:', error)
  }
}

const postComment = async () => {
  if (!newComment.value.trim()) return
  if (!token) return alert('You must be logged in to comment.')

  posting.value = true
  try {
    const response = await axios.post(
      `http://127.0.0.1:8000/api/comments/`,
      { chapter: parseInt(route.params.chapterId), content: newComment.value.trim() },
      { headers: { Authorization: `Token ${token}` } }
    )
    comments.value.unshift(response.data)
    newComment.value = ''
  } catch (error) {
    console.error('Failed to post comment:', error.response?.data || error)
  } finally {
    posting.value = false
  }
}

const deleteComment = async (commentId) => {
  if (!token) return
  try {
    await axios.delete(`http://127.0.0.1:8000/api/comments/${commentId}/`, 
    {
      headers: { Authorization: `Token ${token}` }
    })
    comments.value = comments.value.filter(c => c.id !== commentId)
  } catch (error) {
    console.error('Failed to delete comment:', error)
  }
}

const updateCommentLocal = (updatedComment) => {
  // Update top-level comment
  console.log("Updating comment locally:", updatedComment);
  const topIndex = comments.value.findIndex(c => c.id === updatedComment.id);
  if (topIndex !== -1) {
    comments.value[topIndex] = updatedComment;
    return;
  }

  // Update reply inside any comment
  comments.value.forEach(parent => {
    if (parent.replies) {
      const replyIndex = parent.replies.findIndex(r => r.id === updatedComment.id);
      if (replyIndex !== -1) {
        parent.replies[replyIndex] = updatedComment;
      }
    }
  });
};

const likeComment = async (id) => {
  try {
    const response = await axios.post(
      "http://127.0.0.1:8000/api/comment-votes/vote/",
      {
        comment: id,
        value: 1,  // Make sure your backend expects 'value' (not 'vote')
      },
      { headers: { Authorization: `Token ${token}` } }
    );

    updateCommentLocal(response.data.comment);

    } catch (error) {
      console.error("Failed to like comment:", error);
    }
};

const dislikeComment = async (id) => {
  try {
    const response = await axios.post(
      "http://127.0.0.1:8000/api/comment-votes/vote/",
      {
        comment: id,
        value: -1,
      },
      { headers: { Authorization: `Token ${token}` } }
    );

    updateCommentLocal(response.data.comment);

  } catch (error) {
    console.error("Failed to dislike comment:", error);
  }
};


function goToMangaDetail() {
  router.push({ name: 'MangaDetail', params: { id: route.params.mangaId } })
}

const startEditing = (comment) => {
  editingCommentId.value = comment.id
  editedContent.value = comment.content
}

const cancelEdit = () => {
  editingCommentId.value = null
  editedContent.value = ""
}

const saveEdit = async (commentId) => {
  if (!token) return
  try {
    const response = await axios.patch(
      `http://127.0.0.1:8000/api/comments/${commentId}/`,
      { content: editedContent.value },
      { headers: { Authorization: `Token ${token}` } }
    )
    const index = comments.value.findIndex((c) => c.id === commentId)
    if (index !== -1) comments.value[index] = response.data
    cancelEdit()
  } catch (error) {
    console.error("Failed to edit comment:", error)
  }
}



const goToPrevChapter = () => { if (prevChapter.value) { router.push({ name: 'ChapterReader', params: { mangaId: route.params.mangaId, chapterId: prevChapter.value.id } }) } } 
const goToNextChapter = () => { if (nextChapter.value) { router.push({ name: 'ChapterReader', params: { mangaId: route.params.mangaId, chapterId: nextChapter.value.id } }) } } 
const goToChapter = () => { router.push({ name: 'ChapterReader', params: { mangaId: route.params.mangaId, chapterId: selectedChapterId.value } }) }

const fadeIn = (event) => {
  event.target.classList.remove("opacity-0")
  event.target.classList.add("opacity-100")
}

// Dislike a comment


// --- Lifecycle ---
onMounted(() => {
  loadChapter(parseInt(route.params.chapterId))
  addView(route.params.mangaId)
})

watch(
  () => route.params.chapterId,
  (newId) => loadChapter(parseInt(newId))
)
</script>



<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.6s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
