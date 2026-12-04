<template>
  <div class="app-layout">
    <a class="skip-link" href="#main-content">跳转到主要内容</a>
    <header class="university-header">
      <router-link to="/" class="university-brand" aria-label="返回实训首页">
        <img src="/brand/swjtu-logo.png" alt="西南交通大学 Southwest Jiaotong University" />
      </router-link>
      <span class="university-divider" aria-hidden="true"></span>
      <div class="platform-brand">
        <strong>铁路计算机联锁仿真实训系统</strong>
        <span>RAILWAY INTERLOCKING LAB</span>
      </div>
      <nav class="university-links" aria-label="校院官网链接">
        <a href="https://www.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">学校官网 <span aria-hidden="true">↗</span></a>
        <a href="https://sist.swjtu.edu.cn/" target="_blank" rel="noopener noreferrer">信息学院 <span aria-hidden="true">↗</span></a>
        <a href="https://www.swjtu.edu.cn/xxgk/xswh.htm" target="_blank" rel="noopener noreferrer">交大文化 <span aria-hidden="true">↗</span></a>
      </nav>
    </header>
    <div class="app-body">
      <aside class="layout-aside"><SidebarMenu /></aside>
      <div class="app-workspace">
        <HeaderBar @toggle-menu="mobileMenu = true" />
        <main id="main-content" class="layout-main" tabindex="-1">
          <div class="page-container">
            <router-view v-slot="{ Component, route: currentRoute }">
              <Transition name="swjtu-page" mode="out-in">
                <component :is="Component" :key="transitionKey(currentRoute)" />
              </Transition>
            </router-view>
          </div>
        </main>
      </div>
    </div>
    <el-drawer v-model="mobileMenu" title="功能导航" direction="ltr" size="264px" class="navigation-drawer">
      <SidebarMenu @navigate="mobileMenu = false" />
    </el-drawer>
  </div>
</template>
<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import HeaderBar from './HeaderBar.vue'
import SidebarMenu from './SidebarMenu.vue'

const route = useRoute()
const mobileMenu = ref(false)

function transitionKey(currentRoute) {
  if (currentRoute.path.startsWith('/student/chapter-bank') && currentRoute.path !== '/student/chapter-bank/all') {
    return '/student/chapter-bank'
  }
  return currentRoute.matched[1]?.path || currentRoute.path
}

watch(() => route.path, () => { mobileMenu.value = false })
</script>
