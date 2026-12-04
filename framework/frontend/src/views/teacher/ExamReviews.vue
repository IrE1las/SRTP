<template>
  <section class="op-page exam-page" v-loading="loading">
    <header class="exam-masthead">
      <div>
        <p class="exam-kicker">STANDARD STATION · EXAM GRADING</p>
        <h1>考试批阅</h1>
      </div>
      <div class="exam-tools">
        <router-link to="/exams/manage">考试管理</router-link>
        <el-button @click="load">刷新答卷</el-button>
      </div>
    </header>

    <div class="exam-review-bar">
      <nav class="swjtu-segmented" role="tablist" aria-label="批阅状态筛选">
        <button
          type="button"
          role="tab"
          class="swjtu-segmented__item"
          :class="{ 'is-active': filters.status === 'pending' }"
          :aria-selected="filters.status === 'pending'"
          @click="setStatus('pending')"
        >
          待发布成绩 <span class="swjtu-segmented__count">{{ counts.pending }}</span>
        </button>
        <button
          type="button"
          role="tab"
          class="swjtu-segmented__item"
          :class="{ 'is-active': filters.status === 'published' }"
          :aria-selected="filters.status === 'published'"
          @click="setStatus('published')"
        >
          已发布成绩 <span class="swjtu-segmented__count">{{ counts.published }}</span>
        </button>
        <button
          type="button"
          role="tab"
          class="swjtu-segmented__item"
          :class="{ 'is-active': filters.status === 'all' }"
          :aria-selected="filters.status === 'all'"
          @click="setStatus('all')"
        >
          全部答卷 <span class="swjtu-segmented__count">{{ counts.all }}</span>
        </button>
      </nav>

      <form class="exam-review-filters" @submit.prevent="apply">
        <el-input v-model="filters.search" aria-label="搜索答卷" placeholder="考试名称、姓名、学号或班级" maxlength="150" clearable @clear="apply" />
        <el-button native-type="submit" type="primary">查询</el-button>
        <router-link v-if="filters.exam_id" to="/exams/grading">查看全部考试</router-link>
      </form>
    </div>

    <el-alert v-if="notice" :title="notice" type="error" :closable="false" role="alert"/>

    <section class="exam-list-panel">
      <el-table :data="items" empty-text="暂无符合条件的已交卷答卷。">
        <el-table-column label="考试 / 学生" min-width="240">
          <template #default="{row}">
            <router-link class="exam-row-title" :to="`/exams/manage/attempts/${row.session_id}?from=grading`">{{ row.name }}</router-link>
            <p class="exam-time">{{ row.identity.real_name || '未填姓名' }} · {{ row.identity.student_id || '未填学号' }}<br>{{ row.identity.class_name || '未填班级' }}</p>
          </template>
        </el-table-column>
        <el-table-column label="交卷时间" min-width="190">
          <template #default="{row}">{{ beijingTime(row.submitted_at) }}<p class="exam-time">{{ row.finish_reason_text }}</p></template>
        </el-table-column>
        <el-table-column label="批阅状态" width="140">
          <template #default="{row}"><el-tag :type="row.grade.status==='published'?'success':'warning'">{{ gradeLabels[row.grade.status] || '待批阅' }}</el-tag></template>
        </el-table-column>
        <el-table-column label="成绩" width="110">
          <template #default="{row}">{{ row.grade.score ?? '—' }}</template>
        </el-table-column>
        <el-table-column label="批阅" width="130">
          <template #default="{row}"><router-link :to="`/exams/manage/attempts/${row.session_id}?from=grading`">{{ row.grade.status==='published'?'查看 / 修订':'进入批阅' }}</router-link></template>
        </el-table-column>
      </el-table>
      <ListPager :page="page" :total="total" @change="changePage"/>
    </section>
  </section>
</template>
<script setup>
import '@/features/exams/exam.css'
import { onBeforeUnmount, ref, reactive, watch } from 'vue'
import { useRoute } from 'vue-router'
import ListPager from '@/components/ListPager.vue'
import { examReviews } from '@/api/exams'
import { beijingTime, examError } from '@/domain/exams'
const route=useRoute(),loading=ref(false),notice=ref(''),items=ref([]),total=ref(0),page=ref(1)
const filters=reactive({status:'pending',search:'',exam_id:undefined}),counts=reactive({all:0,pending:0,published:0})
const gradeLabels={ungraded:'待批阅',draft:'成绩草稿',confirmed:'已确认待发布',published:'已发布'}
let serial=0
async function load(){const ticket=++serial;loading.value=true;notice.value='';try{const data=await examReviews({...filters,page:page.value});if(ticket!==serial)return;items.value=data.items;total.value=data.total;Object.assign(counts,data.counts);if(!items.value.length&&page.value>1){page.value=Math.max(1,Math.ceil(total.value/6));await load()}}catch(e){if(ticket===serial)notice.value=examError(e)}finally{if(ticket===serial)loading.value=false}}
function setStatus(status){if(filters.status===status)return;filters.status=status;apply()}
function apply(){page.value=1;load()}
function changePage(value){page.value=value;load()}
watch(()=>route.query.exam_id, value=>{filters.exam_id=/^[1-9]\d*$/.test(String(value||''))?Number(value):undefined;page.value=1;load()},{immediate:true})
onBeforeUnmount(()=>{serial++})
</script>
<style scoped>
.exam-review-bar{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-bottom:18px}
.exam-review-filters{display:flex;gap:10px;align-items:center;flex:1;min-width:260px;max-width:480px}
.exam-review-filters>.el-input{min-width:0;flex:1}
.exam-review-filters>a{white-space:nowrap;font-size:13.5px}
@media(max-width:650px){.exam-review-filters{max-width:none;width:100%}}
</style>
