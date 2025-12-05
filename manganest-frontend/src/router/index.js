import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import AdminLogin from '../views/AdminLogin.vue'
import Auth from '../views/Auth.vue'
import NotFound from '../views/NotFound.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import UserDetail from '../views/UserDetail.vue'

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/auth', name: 'Authentication', component: Auth },
  { path: '/admin/login', name: 'AdminLogin', component: AdminLogin },
  { path: '/admin/dashboard', name: 'AdminDashboard', component: AdminDashboard, meta: { requiresAdmin: true } },
  {path: '/admin/create-user', name: 'CreateUser', component: () => import('../views/AdminCreateUser.vue')},
  {path: '/:pathMatch(.*)*', name: 'NotFound', component: NotFound },
  {path: '/profile/:username', name: 'UserProfile', component: () => import('../views/UserProfile.vue')},
  {path: '/credentials/:id', name: 'UserCredentials', component: () => import('../views/Credentials.vue'), props: true },
  {path: '/manga/:id', name: 'MangaDetail', component: () => import('../views/MangaDetail.vue'), props: true },
  {path: '/advanced-search', name: 'AdvancedSearch', component: () => import('../views/AdvancedSearch.vue')},
  {
      path: '/user/:id',
      name: 'user-detail',
      component: UserDetail,
      props: true, // <-- passes :id as a prop
  },
  {
    path: '/manga/:mangaId/chapter/:chapterId',
    name: 'ChapterReader',
    component: () => import('@/views/ChapterReader.vue'),
  },
  {
  path: '/reading-history',
  name: 'History',
  component: () => import('@/views/ReadingHistory.vue')
}
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const isAdmin = localStorage.getItem('is_admin') == 'true'

  if (to.meta.requiresAdmin) {
    if (isAdmin) {
      next()
    } else {
      next('/404')
    }
  } else {
    next()
  }
})


export default router
