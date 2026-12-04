<template>
  <router-view v-slot="{ Component, route }">
    <component :is="Component" :key="route.meta.examStandalone ? route.params.attemptId : undefined" />
  </router-view>
</template>
