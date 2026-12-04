<template>
  <div class="teacher-dashboard">
    <div class="section-title-row">
      <div class="swjtu-section-pill">
        <span>教学统计概览</span>
        <span class="swjtu-section-pill__en">TEACHING METRICS</span>
      </div>
      <router-link to="/teacher/chapter-bank">客观题库管理 ↗</router-link>
    </div>
    <el-alert v-if="notice" :title="notice" type="error" :closable="false" />
    <el-card shadow="never" v-loading="loading" class="statistics-card">
      <template #header><strong>教学统计</strong></template>
      <el-row :gutter="16">
        <el-col :span="6"><el-statistic title="客观题数量" :value="stats.question_count || 0" /></el-col>
        <el-col :span="6"><el-statistic title="已交卷答卷" :value="stats.submitted_count || 0" /></el-col>
        <el-col :span="6"><el-statistic title="待发布成绩" :value="stats.pending_count || 0" /></el-col>
        <el-col :span="6"><el-statistic title="已发布成绩" :value="stats.published_count || 0" /></el-col>
      </el-row>
    </el-card>
    <div class="teacher-actions">
      <router-link to="/teacher/chapter-bank">
        <div class="action-head"><span class="action-num">01</span><strong>管理客观题库</strong></div>
        <span class="action-en">QUESTION BANK</span>
      </router-link>
      <router-link to="/exams/grading">
        <div class="action-head"><span class="action-num">02</span><strong>进入考试批阅</strong></div>
        <span class="action-en">EXAM GRADING</span>
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import { listChapterQuestions } from '@/api/chapterAuthoring'
import { examReviews } from '@/api/exams'

const stats = ref({})
const notice = ref('')
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    const [bank, reviews] = await Promise.all([listChapterQuestions({limit:1}), examReviews({status:'all'})])
    stats.value = {question_count:bank.total, submitted_count:reviews.counts.all, pending_count:reviews.counts.pending, published_count:reviews.counts.published}
  } catch (error) {
    notice.value = typeof error.response?.data?.detail === 'string' ? error.response.data.detail : '教学数据加载失败，请刷新重试'
  } finally {
    loading.value = false
  }
})
</script>
<style scoped>
.teacher-actions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}
.teacher-actions a {
  background: var(--swjtu-surface);
  border: 1px solid var(--swjtu-border);
  border-top: 3px solid var(--swjtu-cobalt);
  border-radius: var(--swjtu-radius-lg);
  padding: 24px 26px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  box-shadow: var(--swjtu-shadow-xs);
  transition: transform var(--swjtu-dur-base) var(--swjtu-ease-base),
              border-color var(--swjtu-dur-fast) var(--swjtu-ease-fast),
              box-shadow var(--swjtu-dur-base) var(--swjtu-ease-base);
}
.action-head {
  display: flex;
  align-items: center;
  gap: 10px;
}
.action-num {
  display: inline-grid;
  place-items: center;
  width: 26px;
  height: 26px;
  border-radius: var(--swjtu-radius-sm);
  background: var(--swjtu-tint);
  color: var(--swjtu-cobalt);
  font-size: 12.5px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.action-en {
  font-size: 11.5px;
  font-weight: 500;
  letter-spacing: 0.1em;
  color: var(--swjtu-muted);
}
.teacher-actions strong {
  font-size: 18px;
  font-weight: 600;
  color: var(--swjtu-ink);
}
.teacher-actions a:hover {
  transform: translateY(-2px);
  border-color: var(--swjtu-cobalt);
  box-shadow: var(--swjtu-shadow-md);
}
@media (max-width: 600px) { .teacher-actions { grid-template-columns: 1fr; } }
</style>
