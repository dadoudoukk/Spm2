import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/portal/HomeView.vue'
import CalcView from '../views/portal/CalcView.vue'
import LoginView from '../views/admin/LoginView.vue'
import DashboardView from '../views/admin/DashboardView.vue'
import NotFoundView from '../views/error/NotFoundView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/portal/home' },
    { path: '/portal/home', name: 'PortalHome', component: HomeView },
    { path: '/portal/calc', name: 'PortalCalc', component: CalcView },
    { path: '/admin/login', name: 'AdminLogin', component: LoginView },
    { path: '/admin/dashboard', name: 'AdminDashboard', component: DashboardView },
    { path: '/:pathMatch(.*)*', name: 'NotFound', component: NotFoundView },
  ],
})

router.beforeEach((to, from, next) => {
  if (to.path.startsWith('/admin') && to.path !== '/admin/login') {
    const token = localStorage.getItem('token')
    if (!token) {
      next('/admin/login')
      return
    }
    next()
    return
  }
  next()
})

export default router
