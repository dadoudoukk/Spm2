<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const router = useRouter()
const apiBase = 'http://127.0.0.1:8000'
const username = ref('')
const password = ref('')
const loading = ref(false)

async function handleLogin() {
  loading.value = true
  try {
    const res = await axios.post(`${apiBase}/api/login`, {
      username: username.value,
      password: password.value,
    })
    if (res.data && res.data.ok === true) {
      localStorage.setItem('token', res.data.token || '')
      await router.push('/admin/dashboard')
    } else {
      ElMessage.error((res.data && res.data.msg) || '账号或密码错误')
    }
  } catch (e) {
    const msg =
      e.response && e.response.data && e.response.data.msg
        ? e.response.data.msg
        : '账号或密码错误'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="loginPage">
    <div class="loginCard">
      <h1 class="loginTitle">SPM2 预测平台后台管理</h1>
      <el-form class="loginForm" @submit.prevent="handleLogin">
        <el-form-item>
          <el-input v-model="username" placeholder="用户名" size="large" clearable />
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="password"
            type="password"
            placeholder="密码"
            size="large"
            show-password
            clearable
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-button
          class="loginBtn"
          type="primary"
          size="large"
          :loading="loading"
          native-type="submit"
        >
          登录
        </el-button>
      </el-form>
    </div>
  </div>
</template>

<style scoped>
.loginPage {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #050b14;
  background-image: radial-gradient(
      ellipse 120% 80% at 50% 0%,
      rgba(0, 180, 220, 0.18),
      transparent 55%
    ),
    radial-gradient(ellipse 90% 60% at 80% 100%, rgba(30, 80, 160, 0.22), transparent 50%);
}

.loginCard {
  width: 100%;
  max-width: 420px;
  margin: 0 20px;
  padding: 40px 36px 36px;
  border-radius: 16px;
  background: rgba(16, 33, 65, 0.8);
  backdrop-filter: blur(15px);
  border: 1px solid rgba(0, 242, 254, 0.35);
  box-shadow:
    0 0 40px rgba(0, 180, 255, 0.12),
    inset 0 0 60px rgba(0, 100, 200, 0.06);
}

.loginTitle {
  margin: 0 0 28px;
  text-align: center;
  font-size: 1.35rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #e8f4ff;
  text-shadow:
    0 0 12px rgba(0, 242, 254, 0.85),
    0 0 28px rgba(0, 200, 255, 0.45);
}

.loginForm {
  width: 100%;
}

.loginForm :deep(.el-form-item) {
  margin-bottom: 18px;
}

.loginForm :deep(.el-input__wrapper) {
  background: rgba(5, 11, 20, 0.65);
  box-shadow: 0 0 0 1px rgba(0, 242, 254, 0.2) inset;
}

.loginForm :deep(.el-input__inner) {
  color: #e8f4ff;
}

.loginBtn {
  width: 100%;
  margin-top: 8px;
  font-weight: 600;
  letter-spacing: 0.2em;
  border: none;
  background: linear-gradient(135deg, #00c8dc, #0090c8);
  box-shadow:
    0 0 20px rgba(0, 242, 254, 0.45),
    0 0 40px rgba(0, 180, 255, 0.2);
}

.loginBtn:hover {
  filter: brightness(1.08);
  box-shadow:
    0 0 24px rgba(0, 242, 254, 0.55),
    0 0 48px rgba(0, 180, 255, 0.28);
}
</style>
