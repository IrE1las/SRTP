<template>
  <div class="login-page">
    <div class="login-campus-layer" aria-hidden="true">
      <img class="login-campus" src="/brand/swjtu-gate.jpg" alt="" />
      <div class="login-campus-scrim"></div>
    </div>

    <header class="login-topbar">
      <a class="login-university" href="https://www.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">
        <img src="/brand/swjtu-logo.png" alt="西南交通大学 Southwest Jiaotong University" />
      </a>
      <nav class="panel-top-links" aria-label="校院官网链接">
        <a href="https://www.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">学校官网 ↗</a>
        <a href="https://sist.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">信息学院 ↗</a>
        <a href="https://www.swjtu.edu.cn/xxgk/xswh.htm" target="_blank" rel="noopener noreferrer">交大文化 ↗</a>
      </nav>
    </header>

    <main class="login-stage">
      <section class="login-story" aria-label="西南交通大学主题">
        <div class="login-story-content">
          <div class="title-block">
            <h1>铁路计算机联锁仿真实训系统</h1>
            <p class="login-subtitle">RAILWAY INTERLOCKING SIMULATION &amp; TRAINING SYSTEM</p>
            <div class="story-rule" aria-hidden="true"></div>
          </div>

          <!-- 西南交通大学官方十六字校训 -->
          <div class="motto-showcase" aria-label="西南交通大学校训">
            <div class="motto-grid">
              <span>精勤求学</span>
              <i></i>
              <span>敦笃励志</span>
              <i></i>
              <span>果毅力行</span>
              <i></i>
              <span>忠恕任事</span>
            </div>
          </div>
        </div>
      </section>

      <section class="login-panel" aria-label="账号认证">
        <div class="login-card-wrap">
          <div class="login-card">
            <div class="login-card-accent" aria-hidden="true"></div>

            <nav class="login-card-tabs" role="tablist" aria-label="登录与注册切换">
              <button
                type="button"
                role="tab"
                class="login-card-tab"
                :class="{ 'is-active': activeTab === 'login' }"
                :aria-selected="activeTab === 'login'"
                @click="activeTab = 'login'"
              >
                账号登录
              </button>
              <button
                type="button"
                role="tab"
                class="login-card-tab"
                :class="{ 'is-active': activeTab === 'register' }"
                :aria-selected="activeTab === 'register'"
                @click="activeTab = 'register'"
              >
                注册账号
              </button>
            </nav>

            <div class="login-card-body">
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
          </div>
        </div>
      </section>
    </main>

    <footer class="login-footer">
      <span class="story-campus-note">竢实扬华 · 自强不息</span>
    </footer>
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
/* 一体化交大深蓝全屏画布（无缝延展，无生硬白板割裂） */
.login-page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  isolation: isolate;
  color: #ffffff;
  display: flex;
  flex-direction: column;
  padding: 36px 56px 26px;
  background:
    radial-gradient(circle at 84% 26%, rgba(0, 145, 211, 0.28) 0%, transparent 44%),
    radial-gradient(circle at 74% 80%, rgba(148, 188, 255, 0.16) 0%, transparent 46%),
    radial-gradient(circle at 16% 18%, rgba(10, 81, 174, 0.26) 0%, transparent 42%),
    linear-gradient(128deg, #051c48 0%, #093278 46%, #0b4a9c 80%, #072863 100%);
}

/* 左下方完整南门实景：顶部与右侧双向渐隐融入交大蓝全景 */
.login-campus-layer {
  position: absolute;
  left: -10px;
  bottom: -10px;
  width: 72%;
  height: 76%;
  z-index: 0;
  pointer-events: none;
  -webkit-mask-image:
    linear-gradient(
      to bottom,
      transparent 0%,
      rgba(0, 0, 0, 0.22) 14%,
      rgba(0, 0, 0, 0.84) 32%,
      #000000 50%,
      #000000 100%
    ),
    linear-gradient(
      to right,
      #000000 0%,
      #000000 66%,
      rgba(0, 0, 0, 0.65) 82%,
      transparent 100%
    );
  -webkit-mask-composite: source-in;
  mask-image:
    linear-gradient(
      to bottom,
      transparent 0%,
      rgba(0, 0, 0, 0.22) 14%,
      rgba(0, 0, 0, 0.84) 32%,
      #000000 50%,
      #000000 100%
    ),
    linear-gradient(
      to right,
      #000000 0%,
      #000000 66%,
      rgba(0, 0, 0, 0.65) 82%,
      transparent 100%
    );
  mask-composite: intersect;
}
.login-campus {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
  object-position: 92% bottom;
  filter: saturate(0.55) contrast(1.06) brightness(0.92);
}
.login-campus-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    180deg,
    rgba(7, 40, 99, 0.72) 0%,
    rgba(9, 50, 120, 0.40) 34%,
    rgba(10, 74, 158, 0.42) 72%,
    rgba(6, 33, 82, 0.88) 100%
  );
}

/* 顶部统一通栏：左校徽 + 右官方外链 */
.login-topbar {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}
.login-university {
  display: inline-block;
  width: 256px;
  transition: opacity var(--swjtu-dur-fast) var(--swjtu-ease-fast);
}
.login-university:hover {
  opacity: 0.92;
}
.login-university img {
  width: 100%;
  display: block;
}
.panel-top-links {
  display: flex;
  align-items: center;
  gap: 22px;
}
.panel-top-links a {
  font-size: 13.5px;
  color: rgba(219, 234, 254, 0.84);
  letter-spacing: 0.4px;
  transition: color var(--swjtu-dur-fast) var(--swjtu-ease-fast);
}
.panel-top-links a:hover {
  color: #ffffff;
}

/* 中央主体舞台：左品牌与南门景观 / 右通透磨砂玻璃认证卡 */
.login-stage {
  position: relative;
  z-index: 2;
  flex: 1;
  display: grid;
  grid-template-columns: minmax(0, 1.32fr) minmax(390px, 432px);
  gap: 48px;
  align-items: stretch;
}
.login-story {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.login-story-content {
  margin-top: 54px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.title-block h1 {
  font-family: var(--swjtu-font-serif);
  font-size: clamp(24px, 2.55vw, 40px);
  font-weight: 600;
  letter-spacing: 2.2px;
  line-height: 1.3;
  white-space: nowrap;
  margin: 0;
  color: #ffffff;
  text-shadow: 0 2px 18px rgba(4, 22, 56, 0.35);
}
.login-subtitle {
  margin: 14px 0 0;
  color: rgba(214, 232, 253, 0.88);
  font-size: 12.5px;
  letter-spacing: 2.4px;
}
.story-rule {
  width: 78px;
  height: 3px;
  border-radius: 2px;
  background: linear-gradient(90deg, var(--swjtu-gold) 0%, rgba(148, 188, 255, 0.65) 58%, rgba(255, 255, 255, 0) 100%);
  margin-top: 20px;
}

/* 交大校训毛玻璃徽章条 */
.motto-showcase {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  max-width: 100%;
  padding: 14px 24px;
  border-radius: var(--swjtu-radius-lg);
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(10px);
}
.motto-grid {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
  font-family: var(--swjtu-font-serif);
  font-size: 16px;
  letter-spacing: 2.5px;
  color: #f3f7fd;
}
.motto-grid i {
  width: 1px;
  height: 14px;
  background: rgba(230, 217, 172, 0.45);
}

/* 右侧透明背景认证区 + 交大蓝磨砂玻璃登录卡片 */
.login-panel {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  min-width: 0;
  background: transparent;
}
.login-card-wrap {
  width: 100%;
  max-width: 428px;
  padding: 20px 0;
}
.login-card {
  background: linear-gradient(156deg, rgba(15, 62, 138, 0.50) 0%, rgba(7, 34, 84, 0.64) 100%);
  backdrop-filter: blur(22px) saturate(140%);
  -webkit-backdrop-filter: blur(22px) saturate(140%);
  border: 1px solid rgba(186, 218, 255, 0.24);
  border-radius: 14px;
  overflow: hidden;
  box-shadow:
    0 24px 60px rgba(3, 16, 44, 0.44),
    inset 0 1px 0 rgba(255, 255, 255, 0.18);
}
.login-card-accent {
  height: 3px;
  background: linear-gradient(90deg, var(--swjtu-gold) 0%, #5ec2ff 48%, #0a51ae 100%);
}
.login-card-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  background: rgba(4, 22, 56, 0.26);
  border-bottom: 1px solid rgba(186, 218, 255, 0.16);
}
.login-card-tab {
  position: relative;
  min-height: 54px;
  border: 0;
  background: transparent;
  color: rgba(206, 226, 250, 0.72);
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 0.8px;
  cursor: pointer;
  transition: color var(--swjtu-dur-fast) var(--swjtu-ease-fast),
              background var(--swjtu-dur-fast) var(--swjtu-ease-fast);
}
.login-card-tab::after {
  content: "";
  position: absolute;
  left: 28px;
  right: 28px;
  bottom: 0;
  height: 2.5px;
  border-radius: 2px 2px 0 0;
  background: linear-gradient(90deg, #6cc6ff, #cfe9ff);
  transform: scaleX(0);
  transition: transform var(--swjtu-dur-base) var(--swjtu-ease-base);
}
.login-card-tab:hover {
  color: #ffffff;
}
.login-card-tab.is-active {
  background: rgba(255, 255, 255, 0.06);
  color: #ffffff;
  font-weight: 600;
}
.login-card-tab.is-active::after {
  transform: scaleX(1);
}

.login-card-body {
  padding: 30px 32px 34px;
}
.auth-form :deep(.el-form-item) {
  margin-bottom: 20px;
}
.auth-form :deep(.el-form-item__label) {
  font-size: 14px;
  margin-bottom: 7px;
  line-height: 1.45;
  color: #e9f3ff;
  font-weight: 500;
}
.auth-form :deep(.el-form-item.is-required:not(.is-no-asterisk) > .el-form-item__label::before) {
  color: #ff9e9e;
}
.auth-form :deep(.el-form-item__error) {
  color: #ffb3b3;
}
.auth-form :deep(.el-input__wrapper),
.auth-form :deep(.el-select__wrapper) {
  min-height: 44px;
  background: rgba(5, 22, 56, 0.42);
  border-radius: var(--swjtu-radius-sm);
  box-shadow: 0 0 0 1px rgba(176, 212, 255, 0.24) inset;
  transition: box-shadow var(--swjtu-dur-fast) var(--swjtu-ease-fast),
              background var(--swjtu-dur-fast) var(--swjtu-ease-fast);
}
.auth-form :deep(.el-input__wrapper:hover),
.auth-form :deep(.el-select__wrapper:hover) {
  box-shadow: 0 0 0 1px rgba(176, 212, 255, 0.42) inset;
}
.auth-form :deep(.el-input__wrapper.is-focus),
.auth-form :deep(.el-select__wrapper.is-focused) {
  background: rgba(6, 28, 70, 0.64);
  box-shadow:
    0 0 0 1.5px #70c8ff inset,
    0 0 0 4px rgba(112, 200, 255, 0.14);
}
.auth-form :deep(.el-input__inner),
.auth-form :deep(.el-select__selected-item) {
  font-size: 15px;
  color: #ffffff;
}
.auth-form :deep(.el-input__inner::placeholder),
.auth-form :deep(.el-select__placeholder) {
  color: rgba(196, 218, 246, 0.56);
}
.auth-form :deep(.el-input__inner:-webkit-autofill) {
  -webkit-text-fill-color: #ffffff;
  transition: background-color 9999s ease-out 0s;
}
.auth-form :deep(.el-input__prefix),
.auth-form :deep(.el-input__suffix),
.auth-form :deep(.el-select__caret) {
  color: rgba(196, 218, 246, 0.78);
}
.auth-form :deep(.el-input__prefix) {
  margin-right: 6px;
}
.submit-button {
  width: 100%;
  height: 46px;
  margin-top: 8px;
  border-radius: var(--swjtu-radius-sm);
  font-size: 15.5px;
  font-weight: 600;
  letter-spacing: 2px;
  color: #ffffff;
  background: linear-gradient(95deg, #0a51ae 0%, #0075b7 54%, #0091d3 100%);
  border: 1px solid rgba(152, 216, 255, 0.36);
  box-shadow: 0 8px 22px rgba(0, 117, 183, 0.34);
  transition: transform var(--swjtu-dur-fast) var(--swjtu-ease-fast),
              box-shadow var(--swjtu-dur-fast) var(--swjtu-ease-fast),
              filter var(--swjtu-dur-fast) var(--swjtu-ease-fast);
}
.submit-button:hover {
  filter: brightness(1.07);
  transform: translateY(-1px);
  box-shadow: 0 10px 26px rgba(0, 145, 211, 0.42);
}
.submit-button :deep(.el-icon) {
  margin-left: 12px;
}

/* 底部统一通栏 */
.login-footer {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  border-top: 1px solid rgba(255, 255, 255, 0.16);
  padding-top: 16px;
  font-size: 13.5px;
  color: #dbe9fb;
  letter-spacing: 1.4px;
}

.register-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 14px;
}
.full-width {
  width: 100%;
}

@media (max-width: 1240px) {
  .login-page {
    padding: 30px 36px 22px;
  }
  .login-stage {
    grid-template-columns: minmax(0, 1.18fr) minmax(370px, 412px);
    gap: 32px;
  }
  .title-block h1 {
    font-size: clamp(22px, 2.35vw, 32px);
    letter-spacing: 1.4px;
  }
  .motto-showcase {
    padding: 14px 18px;
  }
  .motto-grid {
    font-size: 14.5px;
    gap: 10px;
  }
}
@media (max-width: 960px) {
  .login-page {
    padding: 22px 20px 20px;
  }
  .login-campus-layer {
    inset: -8px;
    width: auto;
    height: auto;
    -webkit-mask-image: none;
    mask-image: none;
  }
  .login-campus {
    object-position: 78% 46%;
  }
  .login-campus-scrim {
    background: linear-gradient(150deg, rgba(5, 28, 72, 0.88) 0%, rgba(9, 50, 120, 0.78) 55%, rgba(6, 33, 82, 0.92) 100%);
  }
  .login-topbar {
    flex-wrap: wrap;
    gap: 12px;
  }
  .login-university {
    width: 196px;
  }
  .panel-top-links {
    gap: 14px;
  }
  .login-stage {
    grid-template-columns: 1fr;
    gap: 20px;
    padding: 20px 0 16px;
  }
  .login-story-content {
    margin-top: 8px;
    gap: 14px;
  }
  .title-block h1 {
    white-space: normal;
    font-size: 25px;
    letter-spacing: 1.5px;
  }
  .login-subtitle {
    font-size: 11px;
    margin-top: 8px;
  }
  .story-rule,
  .motto-showcase {
    display: none;
  }
  .login-panel {
    justify-content: center;
  }
  .login-card-wrap {
    max-width: 440px;
    padding: 4px 0 12px;
  }
  .login-card-body {
    padding: 24px 20px 26px;
  }
  .register-row {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
