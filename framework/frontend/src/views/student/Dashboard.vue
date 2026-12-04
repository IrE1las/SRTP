<template>
  <div class="dashboard-page">
    <div class="section-title-row">
      <div class="swjtu-section-pill">
        <span>学习统计概览</span>
        <span class="swjtu-section-pill__en">STUDY OVERVIEW</span>
      </div>
      <router-link to="/student/history">实验学习记录 ↗</router-link>
    </div>
    <el-card shadow="never" v-loading="loading" class="statistics-card">
      <template #header><strong>学习概览</strong></template>
      <el-row :gutter="16">
        <el-col :span="6"><el-statistic title="练习次数" :value="stats.total_sessions || 0" /></el-col>
        <el-col :span="6"><el-statistic title="完成次数" :value="stats.completed_sessions || 0" /></el-col>
        <el-col :span="6"><el-statistic title="平均分" :value="stats.average_score || 0" /></el-col>
        <el-col :span="6"><el-statistic title="错误操作" :value="stats.wrong_operation_count || 0" /></el-col>
      </el-row>
    </el-card>
    <StudyLinks />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import { getMyStatistics } from '@/api/statistics'
import StudyLinks from '@/components/StudyLinks.vue'

const stats = ref({})
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    stats.value = await getMyStatistics()
  } finally {
    loading.value = false
  }
})
</script>
