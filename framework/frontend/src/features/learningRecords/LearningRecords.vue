<template>
  <main class="learning-records">
    <header class="records-heading">
      <div><h1>实验学习记录</h1></div>
      <button class="refresh-btn" :disabled="loading" @click="records.load">刷新记录</button>
    </header>

    <nav class="swjtu-segmented record-filters" aria-label="实验记录分类">
      <button
        v-for="filter in recordKinds"
        :key="filter.id"
        type="button"
        class="swjtu-segmented__item"
        :class="{ 'is-active': kind === filter.id }"
        :aria-pressed="kind === filter.id"
        @click="records.setKind(filter.id)"
      >
        {{ filter.label }}
        <span class="swjtu-segmented__count">{{ counts[filter.id] || 0 }}</span>
      </button>
    </nav>

    <div v-if="error" class="record-error" role="alert">{{ error }} <button @click="records.load">重新加载</button></div>

    <section v-loading="loading" class="record-list" aria-label="我的实验记录" :aria-busy="loading">
      <article v-for="record in items" :key="record.key" class="record-card">
        <div class="record-summary">
          <div class="record-title">
            <span class="kind-tag">{{ record.kind_label }}</span>
            <span v-if="record.preview" class="preview-tag">教师预览</span>
            <span class="status-label">{{ record.status_label }}</span>
            <h2>{{ record.title }}</h2>
            <time>{{ timeText(record.updated_at || record.started_at) }}</time>
          </div>
          <strong class="record-score">{{ scoreText(record) }}</strong>
        </div>
        <div class="record-bottom">
          <span>{{ operationCountText(record) }}</span>
          <span :class="{ 'has-errors': record.error_count > 0 }">{{ errorCountText(record) }}</span>
          <button @click="open(record)">查看过程与反馈 →</button>
        </div>
      </article>
      <el-empty v-if="!loading && !error && !items.length" description="暂无此类实验记录">
        <router-link to="/student/lab-topics">进入实验专题 →</router-link>
      </el-empty>
    </section>

    <el-pagination v-if="total > 20" class="records-pagination" :current-page="page" :page-size="20" :total="total" layout="prev, pager, next, total" @current-change="records.setPage" />

    <el-drawer v-model="drawerOpen" :title="selected?.title || '实验记录'" size="min(760px, 96vw)" destroy-on-close>
      <div v-loading="detailLoading" class="record-detail" :aria-busy="detailLoading">
        <div v-if="detailError" class="record-error" role="alert">{{ detailError }} <button @click="records.open(selected)">重试</button></div>
        <template v-if="detail">
          <div class="detail-summary">
            <div>
              <span>{{ detail.kind_label }} · {{ detail.status_label }}</span>
              <time>{{ timeText(detail.started_at) }}</time>
            </div>
            <strong>{{ scoreText(detail) }}</strong>
          </div>
          <router-link v-if="detail.continue_path?.startsWith('/student/')" class="source-link" :to="detail.continue_path" @click="drawerOpen = false">
            {{ detail.kind === 'simulation' ? '进入仿真操作台' : '进入原实验 / 回放' }} →
          </router-link>

          <nav class="swjtu-tabs detail-tabs" aria-label="记录详情分类">
            <button
              type="button"
              class="swjtu-tabs__item"
              :class="{ 'is-active': detailTab === 'operations' }"
              :aria-pressed="detailTab === 'operations'"
              @click="detailTab = 'operations'"
            >
              操作过程 <span class="swjtu-tabs__badge">{{ detail.operations?.length || 0 }}</span>
            </button>
            <button
              type="button"
              class="swjtu-tabs__item"
              :class="{ 'is-active': detailTab === 'feedback' }"
              :aria-pressed="detailTab === 'feedback'"
              @click="detailTab = 'feedback'"
            >
              错误与教学反馈 <span class="swjtu-tabs__badge">{{ detail.errors?.length || 0 }}</span>
            </button>
          </nav>

          <Transition name="swjtu-tab" mode="out-in">
            <div v-if="detailTab === 'operations'" key="operations">
              <ol v-if="detail.operations?.length" class="operation-timeline">
                <li v-for="(operation,index) in detail.operations" :key="operation.id || index" :class="{rejected:operation.accepted===false}">
                  <span class="step-number">{{ operation.sequence || index+1 }}</span>
                  <div>
                    <div class="operation-title">
                      <strong>{{ operationLabel(operation.action) }}<span v-if="operation.target"> · {{ operation.target }}</span></strong>
                      <time>{{ timeText(operation.time) }}</time>
                    </div>
                    <p>{{ operation.message }}</p>
                    <span v-if="operation.accepted===false" class="operation-state">操作未执行</span>
                    <span v-else-if="operation.accepted===true" class="operation-state accepted">已执行</span>
                  </div>
                </li>
              </ol>
              <p v-else class="empty-note">暂无逐步操作记录，请切换至“错误与教学反馈”查看提交结果。</p>
            </div>
            <section v-else key="feedback" class="teaching-feedback" aria-label="错误与教学反馈">
              <div v-if="detail.errors?.length" class="error-points">
                <h2>错误点</h2>
                <article v-for="(item,index) in detail.errors" :key="index">
                  <strong>{{ item.label }}</strong>
                  <p>{{ item.message }}</p>
                  <p v-if="item.correction" class="correction">{{ item.correction }}</p>
                  <span v-if="item.devices?.length" class="related-devices">相关设备：{{ item.devices.join('、') }}</span>
                </article>
              </div>
              <p v-else class="empty-note">{{ detail.status === 'in_progress' && detail.score == null ? '本次实验尚未形成最终评分。' : '本记录暂无已判定的错误点。' }}</p>
              <article v-for="(feedback,index) in detail.feedback || []" :key="index" class="feedback-card" :class="{ 'ai-feedback': feedback.source === 'ai' }">
                <span class="feedback-source">{{ feedbackLabel(feedback.source) }}</span>
                <h3 v-if="feedback.title">{{ feedback.title }}</h3>
                <p>{{ feedback.text }}</p>
                <time v-if="feedback.time">{{ timeText(feedback.time) }}</time>
              </article>
              <p v-if="!detail.feedback?.length" class="empty-note">暂无教学解析或教师评语。</p>
              <article v-if="detail.notes" class="feedback-card"><span class="feedback-source">学生观察记录</span><p>{{ detail.notes }}</p></article>
            </section>
          </Transition>
        </template>
      </div>
    </el-drawer>
  </main>
</template>
<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import request from '@/utils/request'
import { createLearningRecords, recordKinds, scoreText, timeText, operationLabel, feedbackLabel, operationCountText, errorCountText } from './useLearningRecords.js'
const route = useRoute(), records = createLearningRecords({ get: (url, config) => request.get(url, config) })
const { items, counts, total, kind, page, loading, error, selected, detail, detailLoading, detailError } = records
const detailTab = ref('operations')
const drawerOpen = computed({ get: () => Boolean(selected.value), set: value => { if (!value) records.close() } })
function open(record) { detailTab.value = 'operations'; records.open(record) }
onMounted(async () => { await records.setKind(route.query.kind || 'all'); if (route.query.record && route.query.kind) open({ kind: route.query.kind, record_id: route.query.record }) })
onBeforeUnmount(records.dispose)
</script>
<style scoped>
.learning-records{width:100%;margin:0;color:var(--swjtu-ink)}
.records-heading{display:flex;justify-content:space-between;align-items:center;gap:18px;margin-bottom:18px}
.records-heading h1{font-size:var(--swjtu-text-h1);margin:0;font-weight:600}
.refresh-btn{font:inherit;border:1px solid var(--swjtu-border-strong);background:var(--swjtu-surface);border-radius:var(--swjtu-radius-sm);color:var(--swjtu-cobalt);padding:8px 14px;cursor:pointer;font-size:13.5px;transition:background var(--swjtu-dur-fast) var(--swjtu-ease-fast)}
.refresh-btn:hover:not(:disabled){background:var(--swjtu-tint)}
.refresh-btn:disabled{opacity:.5;cursor:wait}
.record-filters{margin-bottom:18px}
.record-list{display:grid;gap:12px;min-height:120px}
.record-card{background:var(--swjtu-surface);border:1px solid var(--swjtu-border);border-left:3.5px solid var(--swjtu-cobalt);border-radius:var(--swjtu-radius-md);padding:18px 20px;box-shadow:var(--swjtu-shadow-xs);transition:border-color var(--swjtu-dur-fast) var(--swjtu-ease-fast),box-shadow var(--swjtu-dur-base) var(--swjtu-ease-base)}
.record-card:hover{border-color:var(--swjtu-cobalt);box-shadow:var(--swjtu-shadow-sm)}
.record-summary{display:flex;justify-content:space-between;align-items:center;gap:20px}
.kind-tag{font-size:12px;color:var(--swjtu-cobalt);background:var(--swjtu-tint);padding:3px 8px;border-radius:4px;font-weight:500}
.preview-tag{font-size:12px;margin-left:7px;color:var(--swjtu-warning)}
.status-label{font-size:12px;margin-left:9px;color:var(--swjtu-muted)}
.record-title h2{font-size:16.5px;font-weight:600;line-height:1.55;margin:10px 0 5px;color:var(--swjtu-ink)}
.record-title time{font-size:12px;color:var(--swjtu-muted);font-variant-numeric:tabular-nums}
.record-score{font-size:18px;font-weight:600;text-align:right;color:var(--swjtu-navy);max-width:40%;line-height:1.6;font-variant-numeric:tabular-nums}
.record-bottom{display:flex;align-items:center;gap:18px;border-top:1px solid var(--swjtu-border-light);margin-top:14px;padding-top:11px;color:var(--swjtu-muted);font-size:13px}
.record-bottom .has-errors{color:var(--swjtu-danger)}
.record-bottom button{margin-left:auto;color:var(--swjtu-cobalt);border:0;background:none;padding:5px 0;font-weight:500;cursor:pointer}
.record-bottom button:hover{text-decoration:underline}
.record-error{background:var(--swjtu-danger-bg);color:var(--swjtu-danger);padding:12px 15px;border-radius:var(--swjtu-radius-sm);margin-bottom:14px;font-size:13.5px}
.record-error button{margin-left:12px;border:0;background:none;color:var(--swjtu-cobalt);cursor:pointer}
.records-pagination{margin-top:20px;justify-content:center}
.record-detail{min-height:160px;color:var(--swjtu-text)}
.detail-summary{display:flex;align-items:center;justify-content:space-between;gap:18px;padding-bottom:14px;border-bottom:1px solid var(--swjtu-border-light)}
.detail-summary span{font-size:13.5px;color:var(--swjtu-muted)}
.detail-summary time{display:block;font-size:12px;color:var(--swjtu-muted);margin-top:5px}
.detail-summary strong{font-size:21px;color:var(--swjtu-navy);font-weight:600;font-variant-numeric:tabular-nums}
.source-link{display:inline-block;color:var(--swjtu-cobalt);font-size:13.5px;font-weight:500;margin:14px 0 6px}
.detail-tabs{margin-top:10px;margin-bottom:16px}
.operation-timeline{list-style:none;margin:0;padding:0}
.operation-timeline li{display:flex;gap:14px;padding:14px 0;border-bottom:1px solid var(--swjtu-border-light)}
.operation-timeline li>div{flex:1;min-width:0}
.step-number{display:grid;place-items:center;flex-shrink:0;width:26px;height:26px;border-radius:50%;background:var(--swjtu-tint);color:var(--swjtu-cobalt);font-size:12px;font-weight:600;font-variant-numeric:tabular-nums}
.operation-title{display:flex;align-items:baseline;justify-content:space-between;gap:12px}
.operation-title strong{font-size:14px;font-weight:600;line-height:1.6;overflow-wrap:anywhere;color:var(--swjtu-ink)}
.operation-title time{font-size:11.5px;color:var(--swjtu-muted);white-space:nowrap}
.operation-timeline p{font-size:13.5px;line-height:1.8;margin:6px 0;white-space:pre-wrap;overflow-wrap:anywhere;color:var(--swjtu-text)}
.operation-state{font-size:12px;color:var(--swjtu-danger)}
.operation-state.accepted{color:var(--swjtu-success)}
.rejected .step-number{background:var(--swjtu-danger-bg);color:var(--swjtu-danger)}
.empty-note{font-size:13.5px;color:var(--swjtu-muted);line-height:1.85;margin:16px 0}
.error-points h2{font-size:16px;font-weight:600;margin:14px 0}
.error-points article{border-left:3px solid var(--swjtu-warning);background:#fffaf4;padding:13px 15px;margin-bottom:12px;border-radius:var(--swjtu-radius-sm)}
.error-points strong{font-size:14px;font-weight:600}
.error-points p,.feedback-card p{font-size:13.5px;line-height:1.85;margin:8px 0;white-space:pre-wrap;overflow-wrap:anywhere}
.error-points .correction{color:var(--swjtu-success)}
.related-devices{font-size:12px;color:var(--swjtu-muted)}
.feedback-card{padding:16px;border:1px solid var(--swjtu-border);border-radius:var(--swjtu-radius-md);margin:14px 0;background:var(--swjtu-surface-soft)}
.feedback-card.ai-feedback{background:var(--swjtu-tint-subtle);border-color:#c3dcf2}
.feedback-source{font-size:12px;font-weight:600;color:var(--swjtu-cobalt)}
.feedback-card h3{font-size:15px;font-weight:600;line-height:1.6;margin:8px 0}
.feedback-card time{font-size:11.5px;color:var(--swjtu-muted)}
@media(max-width:600px){
  .record-card{padding:14px}
  .record-summary{align-items:flex-start;gap:10px}
  .record-score{font-size:15px;max-width:35%}
  .record-bottom{gap:10px;font-size:12px;flex-wrap:wrap}
  .operation-title{flex-direction:column;gap:3px}
}
</style>
