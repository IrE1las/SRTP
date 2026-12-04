<template>
  <div class="login-page">
    <section class="login-story" aria-label="西南交通大学主题">
      <img class="login-campus" src="/brand/swjtu-campus.png" alt="西南交通大学校门" />
      <svg class="login-arch-ornament" viewBox="0 0 600 420" fill="none" aria-hidden="true">
        <path d="M90 420V210C90 94 184 18 300 18C416 18 510 94 510 210V420" stroke="currentColor" stroke-width="1.2" />
        <path d="M136 420V216C136 122 209 56 300 56C391 56 464 122 464 216V420" stroke="currentColor" stroke-width="0.9" stroke-dasharray="5 6" />
        <line x1="20" y1="362" x2="580" y2="362" stroke="currentColor" stroke-width="1" />
        <line x1="20" y1="378" x2="580" y2="378" stroke="currentColor" stroke-width="0.8" />
      </svg>
      <a class="login-university" href="https://www.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">
        <img src="/brand/swjtu-logo.png" alt="西南交通大学 Southwest Jiaotong University" />
      </a>
      <div class="login-story-content">
        <p class="login-eyebrow"><span></span> RAILWAY INTERLOCKING LAB</p>
        <h1>铁路计算机联锁<br /><span>仿真实训系统</span></h1>
        <div class="story-rule"></div>
      </div>
      <div class="story-footer">
        <span>竢实扬华 · 自强不息</span>
        <nav class="story-links" aria-label="校院官网">
          <a href="https://www.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">学校官网 ↗</a>
          <a href="https://sist.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">信息学院 ↗</a>
          <a href="https://www.swjtu.edu.cn/xxgk/xswh.htm" target="_blank" rel="noopener noreferrer">交大文化 ↗</a>
        </nav>
      </div>
    </section>

    <section class="login-panel">
      <div class="login-panel-top">
        <span>SRTP <i>/</i> 西南交通大学</span>
        <div class="panel-top-links">
          <a href="https://www.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">学校官网 ↗</a>
          <a href="https://sist.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">信息学院 ↗</a>
        </div>
      </div>

      <div class="login-form-wrap">
        <p class="form-eyebrow">RAILWAY INTERLOCKING LAB</p>
        <h2>{{ activeTab === 'login' ? '用户登录' : '注册账号' }}</h2>
        <p class="form-intro">铁路计算机联锁仿真实训系统</p>

        <div class="swjtu-segmented login-mode-switch" role="tablist" aria-label="登录与注册切换">
          <button
            type="button"
            role="tab"
            class="swjtu-segmented__item"
            :class="{ 'is-active': activeTab === 'login' }"
            :aria-selected="activeTab === 'login'"
            @click="activeTab = 'login'"
          >
            账号登录
          </button>
          <button
            type="button"
            role="tab"
            class="swjtu-segmented__item"
            :class="{ 'is-active': activeTab === 'register' }"
            :aria-selected="activeTab === 'register'"
            @click="activeTab = 'register'"
          >
            注册账号
          </button>
        </div>

        <Transition name="swjtu-tab" mode="out-in">
          <el-form
            v-if="activeTab === 'login'"
            key="login"
            ref="loginFormRef"
            class="auth-form"
            :model="loginForm"
            :rules="loginRules"
            label-position="top"
            size="large"
            @submit.prevent="handleLogin"
          >
            <el-form-item label="用户名" prop="username">
              <el-input v-model.trim="loginForm.username" placeholder="请输入用户名" autocomplete="username" :prefix-icon="User" />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" show-password autocomplete="current-password" :prefix-icon="Lock" />
            </el-form-item>
            <el-button native-type="submit" type="primary" class="submit-button" :loading="loginLoading">
              登录 <el-icon><Right /></el-icon>
            </el-button>
          </el-form>

          <el-form
            v-else
            key="register"
            ref="registerFormRef"
            class="auth-form"
            :model="registerForm"
            :rules="registerRules"
            label-position="top"
            size="large"
            @submit.prevent="handleRegister"
          >
            <el-form-item label="用户名" prop="username">
              <el-input v-model.trim="registerForm.username" placeholder="3-50 位用户名" autocomplete="username" />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="registerForm.password" type="password" show-password placeholder="至少 6 位" autocomplete="new-password" />
            </el-form-item>
            <div class="register-row">
              <el-form-item label="真实姓名" prop="real_name">
                <el-input v-model.trim="registerForm.real_name" placeholder="请输入真实姓名" autocomplete="name" />
              </el-form-item>
              <el-form-item label="角色" prop="role">
                <el-select v-model="registerForm.role" class="full-width">
                  <el-option label="学生" value="student" />
                  <el-option label="教师" value="teacher" />
                </el-select>
              </el-form-item>
            </div>
            <div v-if="registerForm.role === 'student'" class="register-row">
              <el-form-item label="学号" prop="student_id">
                <el-input v-model.trim="registerForm.student_id" placeholder="请输入学号" />
              </el-form-item>
              <el-form-item label="班级" prop="class_name">
                <el-input v-model.trim="registerForm.class_name" placeholder="请输入班级" />
              </el-form-item>
            </div>
            <el-button native-type="submit" type="primary" class="submit-button" :loading="registerLoading">
              创建账号 <el-icon><Right /></el-icon>
            </el-button>
          </el-form>
        </Transition>
      </div>

      <footer class="login-panel-footer">
        <span>西南交通大学 · 铁路计算机联锁仿真实训系统</span>
      </footer>
    </section>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { User, Lock, Right } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useRoute, useRouter } from 'vue-router'

import { register } from '@/api/auth'
import { roleHomeMap } from '@/router'
import { useUserStore } from '@/store/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const activeTab = ref('login')
const loginFormRef = ref()
const registerFormRef = ref()
const loginLoading = ref(false)
const registerLoading = ref(false)

const loginForm = reactive({
  username: '',
  password: '',
})

const registerForm = reactive({
  username: '',
  password: '',
  real_name: '',
  role: 'student',
  student_id: '',
  class_name: '',
})

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度应为 3-50 位', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 128, message: '密码长度应为 6-128 位', trigger: 'blur' },
  ],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
}

async function handleLogin() {
  if (loginLoading.value) return
  if (!await loginFormRef.value.validate().catch(() => false)) return
  loginLoading.value = true
  try {
    const user = await userStore.login({ ...loginForm })
    ElMessage.success('登录成功')
    const redirect = route.query.redirect
    router.push(typeof redirect === 'string' ? redirect : roleHomeMap[user.role])
  } catch (error) {
    if (error.response?.status === 401) ElMessage.error('用户名或密码不正确，请重新输入')
    // Other API errors are displayed by the shared request interceptor.
  } finally {
    loginForm.password = ''
    loginLoading.value = false
  }
}

async function handleRegister() {
  if (registerLoading.value) return
  if (!await registerFormRef.value.validate().catch(() => false)) return
  registerLoading.value = true
  try {
    await register({ ...registerForm })
    ElMessage.success('注册成功，请登录')
    activeTab.value = 'login'
    loginForm.username = registerForm.username
    loginForm.password = ''
  } catch {
    // The shared request interceptor displays the registration error.
  } finally {
    registerForm.password = ''
    registerLoading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 52% 48%;
  background: var(--swjtu-surface);
}
.login-story {
  position: relative;
  background: var(--swjtu-navy-deep);
  min-height: 100vh;
  overflow: hidden;
  color: #ffffff;
  isolation: isolate;
  display: flex;
  flex-direction: column;
  padding: 40px 52px 30px;
}
.login-campus {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 38% center;
  z-index: -3;
}
.login-story::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -2;
  background: linear-gradient(155deg, rgba(7, 40, 99, 0.88) 0%, rgba(10, 81, 174, 0.78) 52%, rgba(7, 40, 99, 0.94) 100%);
}
.login-story::after {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  background: radial-gradient(circle at 18% 82%, rgba(0, 145, 211, 0.24) 0%, transparent 56%);
}
.login-arch-ornament {
  position: absolute;
  right: -40px;
  bottom: 48px;
  width: min(460px, 72%);
  color: rgba(210, 232, 255, 0.14);
  z-index: -1;
  pointer-events: none;
}
.login-university {
  display: inline-block;
  width: 264px;
}
.login-university img {
  width: 100%;
  display: block;
}
.login-story-content {
  margin: auto 0;
  padding: 48px 0 72px;
}
.login-eyebrow {
  display: flex;
  align-items: center;
  gap: 14px;
  color: #cfe3fb;
  font-size: 13px;
  letter-spacing: 2.6px;
  margin: 0 0 26px;
}
.login-eyebrow span {
  width: 30px;
  height: 2px;
  background: var(--swjtu-gold);
}
.login-story h1 {
  font-family: var(--swjtu-font-serif);
  font-size: clamp(34px, 3.6vw, 52px);
  font-weight: 600;
  letter-spacing: 4px;
  line-height: 1.45;
  margin: 0;
  color: #ffffff;
}
.login-story h1 span {
  color: #e9f2fc;
}
.story-rule {
  width: 68px;
  height: 3px;
  border-radius: 2px;
  background: linear-gradient(90deg, var(--swjtu-gold), rgba(230, 217, 172, 0.15));
  margin-top: 28px;
}
.story-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.22);
  padding-top: 18px;
  font-size: 14px;
  color: #d0e2f7;
  letter-spacing: 1px;
}
.story-links {
  display: flex;
  align-items: center;
  gap: 18px;
}
.story-links a {
  color: #e4effc;
  font-size: 13.5px;
}
.story-links a:hover {
  color: #ffd71c;
}

.login-panel {
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 36px 52px 26px;
  background: var(--swjtu-surface);
}
.login-panel-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  color: var(--swjtu-muted);
  font-size: 13.5px;
  letter-spacing: 0.6px;
}
.login-panel-top i {
  font-style: normal;
  color: var(--swjtu-border-strong);
  margin: 0 7px;
}
.panel-top-links {
  display: flex;
  gap: 16px;
}
.panel-top-links a {
  font-size: 13.5px;
  color: var(--swjtu-muted);
}
.panel-top-links a:hover {
  color: var(--swjtu-cobalt);
}

.login-form-wrap {
  width: 100%;
  max-width: 400px;
  margin: auto;
  padding: 40px 0 52px;
}
.form-eyebrow {
  font-size: 12px;
  color: var(--swjtu-cobalt);
  letter-spacing: 2.2px;
  font-weight: 600;
  margin: 0 0 10px;
}
.login-form-wrap h2 {
  margin: 0;
  font-size: 28px;
  font-weight: 600;
  color: var(--swjtu-ink);
}
.form-intro {
  color: var(--swjtu-muted);
  font-size: 14.5px;
  margin: 8px 0 26px;
}
.login-mode-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  width: 100%;
  margin-bottom: 26px;
}
.login-mode-switch .swjtu-segmented__item {
  justify-content: center;
  min-height: 40px;
}
.auth-form :deep(.el-form-item) {
  margin-bottom: 20px;
}
.auth-form :deep(.el-form-item__label) {
  font-size: 14px;
  margin-bottom: 7px;
  line-height: 1.45;
  color: var(--swjtu-text);
}
.auth-form :deep(.el-input__wrapper),
.auth-form :deep(.el-select__wrapper) {
  min-height: 44px;
  background: var(--swjtu-surface-soft);
  border-radius: var(--swjtu-radius-sm);
  box-shadow: 0 0 0 1px var(--swjtu-border) inset;
  transition: box-shadow var(--swjtu-dur-fast) var(--swjtu-ease-fast),
              background var(--swjtu-dur-fast) var(--swjtu-ease-fast);
}
.auth-form :deep(.el-input__wrapper.is-focus),
.auth-form :deep(.el-select__wrapper.is-focused) {
  background: #ffffff;
  box-shadow: 0 0 0 1.5px var(--swjtu-cobalt) inset;
}
.auth-form :deep(.el-input__inner) {
  font-size: 15px;
}
.auth-form :deep(.el-input__prefix) {
  margin-right: 6px;
  color: var(--swjtu-muted);
}
.submit-button {
  width: 100%;
  height: 46px;
  margin-top: 6px;
  border-radius: var(--swjtu-radius-sm);
  font-size: 15.5px;
  font-weight: 600;
  letter-spacing: 2px;
  background: linear-gradient(95deg, var(--swjtu-navy) 0%, var(--swjtu-cobalt) 100%);
  border-color: var(--swjtu-cobalt);
  box-shadow: 0 6px 16px rgba(10, 81, 174, 0.2);
}
.submit-button:hover {
  background: linear-gradient(95deg, var(--swjtu-navy-deep) 0%, var(--swjtu-navy) 100%);
  border-color: var(--swjtu-navy);
}
.submit-button :deep(.el-icon) {
  margin-left: 12px;
}
.login-panel-footer {
  display: flex;
  justify-content: center;
  color: var(--swjtu-muted);
  font-size: 12.5px;
  padding-top: 12px;
  border-top: 1px solid var(--swjtu-border-light);
}
.register-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 14px;
}
.full-width {
  width: 100%;
}

@media (max-width: 1100px) {
  .login-story { padding: 34px; }
  .login-panel { padding: 32px 34px 24px; }
  .story-footer { flex-direction: column; align-items: flex-start; gap: 10px; }
}
@media (max-width: 760px) {
  .login-page { grid-template-columns: 1fr; }
  .login-story { min-height: 220px; padding: 24px; }
  .login-university { width: 196px; }
  .login-story-content { margin: 0; padding: 28px 0 8px; }
  .login-story h1 { font-size: 28px; letter-spacing: 2px; }
  .login-eyebrow { margin-bottom: 10px; font-size: 11.5px; }
  .story-rule, .story-footer, .login-arch-ornament { display: none; }
  .login-panel { padding: 24px 22px; min-height: calc(100vh - 220px); }
  .login-form-wrap { padding: 28px 0 32px; }
  .register-row { grid-template-columns: 1fr; gap: 0; }
}
</style>
