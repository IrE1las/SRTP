<template>
  <main class="lab-page" v-loading="loading">
    <header class="lab-heading">
      <div><h1>实验专题</h1></div>
      <div class="heading-actions">
        <router-link class="lab-action-link" to="/student/history?kind=lab">我的实验记录</router-link>
        <router-link v-if="canReview" class="lab-action-link" :to="user.isAdmin?'/admin/grading':'/teacher/grading'">批阅中心</router-link>
      </div>
    </header>

    <p v-if="notice" class="notice" role="alert">{{ notice }}</p>

    <nav v-if="topics.length" class="swjtu-topic-bar" aria-label="实验专题目录">
      <button
        v-for="topic in topics"
        :key="topic.id"
        type="button"
        class="swjtu-topic-bar__item"
        :class="{ 'is-active': topic.id === topicId }"
        :aria-pressed="topic.id === topicId"
        :title="`实验 ${topic.id} · ${topic.title}`"
        @click="chooseTopic(topic.id)"
      >
        <span class="swjtu-topic-bar__num">{{ String(topic.id).padStart(2, '0') }}</span>
        <span class="swjtu-topic-bar__text">
          <span class="swjtu-topic-bar__title">{{ topic.title }}</span>
          <span class="swjtu-topic-bar__sub">{{ topic.id <= 4 ? '标准站操作观察' : '原图联锁表' }}</span>
        </span>
      </button>
    </nav>

    <section class="course-workspace">
      <header v-if="activeTopic" class="course-heading">
        <div>
          <span class="course-label">实验 {{ String(activeTopic.id).padStart(2, '0') }} · {{ activeTopic.id <= 4 ? '标准站' : '原图站场' }}</span>
          <h2>{{ activeTopic.title }}</h2>
          <p v-if="canReview && activeTopic.objective">{{ activeTopic.objective }}</p>
        </div>
        <span class="course-count">{{ topicQuestions.length }} 道题</span>
      </header>

      <section v-if="topicQuestions.length" class="question-nav-bar" aria-label="专题内题目切换">
        <div class="question-strip-row">
          <div class="question-index-pills" role="tablist" aria-label="题号选择">
            <button
              v-for="q in topicQuestions"
              :key="q.key"
              type="button"
              role="tab"
              class="q-pill"
              :class="{ active: selectedKey === q.key, submitted: attempts.some(a => a.question_id === q.id) }"
              :aria-selected="selectedKey === q.key"
              :title="`${String(q.sequence).padStart(2, '0')} · ${q.title}`"
              @click="chooseQuestion(q.key)"
            >
              <span>{{ String(q.sequence).padStart(2, '0') }}</span>
              <i v-if="attempts.some(a => a.question_id === q.id)" class="q-pill-dot" aria-label="已提交"></i>
            </button>
          </div>
          <div class="question-strip-tools">
            <button type="button" class="q-step-btn" :disabled="currentQuestionIndex <= 0 || submitting" @click="stepQuestion(-1)">← 上一题</button>
            <button type="button" class="q-step-btn" :disabled="currentQuestionIndex >= topicQuestions.length - 1 || submitting" @click="stepQuestion(1)">下一题 →</button>
            <button type="button" class="q-drawer-toggle" :aria-expanded="questionDirectoryOpen" @click="questionDirectoryOpen = !questionDirectoryOpen">
              {{ questionDirectoryOpen ? '收起题单' : `展开题单 (${topicQuestions.length})` }}
            </button>
          </div>
        </div>

        <Transition name="swjtu-fade">
          <div v-if="questionDirectoryOpen" class="question-directory-grid">
            <button
              v-for="q in topicQuestions"
              :key="q.key"
              type="button"
              class="q-dir-item"
              :class="{ active: selectedKey === q.key }"
              @click="chooseQuestion(q.key); questionDirectoryOpen = false"
            >
              <span class="q-dir-num">{{ String(q.sequence).padStart(2, '0') }}</span>
              <span class="q-dir-title"><Notation :text="q.title" /></span>
              <small v-if="attempts.some(a => a.question_id === q.id)">已提交</small>
            </button>
          </div>
        </Transition>
      </section>

      <Transition name="swjtu-tab" mode="out-in">
        <article v-if="question" :key="question.key" class="workspace" :aria-busy="submitting">
          <div class="question-title">
            <div>
              <span class="tag">{{ question.level }} · {{ question.kinds.join(' / ') }}</span>
              <h2><Notation :text="question.title"/></h2>
            </div>
            <span class="grading-label">客观项 {{ question.automatic_max }} 分<br>教师评阅 {{ question.manual_max }} 分</span>
          </div>
          <p class="prompt"><Notation :text="question.prompt"/></p>
          <aside v-if="question.conditions.length" class="conditions"><strong>本题条件</strong><p v-for="condition in question.conditions" :key="condition"><Notation :text="condition"/></p></aside>
          <section v-if="question.topic<=4" class="standard-observation"><details open><summary>标准站操作观察<span>本题场景独立，操作不会代填答案</span></summary><TheorySimulationConsole :key="question.key" :question-key="question.key" /></details></section>
          <div v-else class="diagram-wrap"><ClassicStationCanvas :answer="emptyDiagram" :focus="focus" reference-mode @inspect="inspect"/><div class="device-readout"><span v-if="focus"><Notation :text="focus.code"/> · {{ deviceDescription }}</span><span v-else>点选设备后，在此查看名称和位置。</span></div></div>
          <form @submit.prevent="submit" class="answer-form">
            <div class="form-caption"><h3>实验作答</h3><details class="answer-help"><summary>填写说明</summary><p>保留（反位）、[防护]、{带动}及 &lt;条件&gt;记号。</p></details></div>
            <fieldset :disabled="submitting">
              <section v-for="(field,index) in question.fields" :key="field.id" :id="`field-${field.id}`" class="answer-field">
                <div class="field-heading"><label :for="`answer-${field.id}`"><span>{{ index+1 }}</span><Notation :text="field.label"/></label><small>{{ field.kind==='essay' ? '教师评阅' : '自动核对' }} · {{ field.points }}分</small></div>
                <div v-if="field.kind==='choice'" class="choice-group" role="radiogroup" :aria-label="field.label"><label v-for="option in field.options" :key="option" :class="{selected:answers[field.id]===option}"><input type="radio" :name="field.id" :value="option" v-model="answers[field.id]"><Notation :text="option"/></label></div>
                <div v-else-if="field.kind==='multi'" class="choice-group"><label v-for="option in field.options" :key="option" :class="{selected:answers[field.id]?.includes(option)}"><input type="checkbox" :value="option" v-model="answers[field.id]"><Notation :text="option"/></label></div>
                <ol v-else-if="field.kind==='order'" class="order-list"><li v-for="(option,i) in answers[field.id]" :key="option"><span>{{ i+1 }}.</span><Notation :text="option"/><button type="button" :aria-label="`上移${option}`" :disabled="i===0" @click="move(field.id,i,-1)">↑</button><button type="button" :aria-label="`下移${option}`" :disabled="i===answers[field.id].length-1" @click="move(field.id,i,1)">↓</button></li></ol>
                <template v-else-if="field.kind==='cell'"><input :id="`answer-${field.id}`" type="text" v-model="answers[field.id]" maxlength="6000" autocomplete="off" placeholder="按本站填写设备和符号"><p v-if="answers[field.id]" class="notation-preview">记号预览：<Notation :text="answers[field.id]"/></p></template>
                <template v-else><textarea :id="`answer-${field.id}`" v-model="answers[field.id]" rows="4" maxlength="6000" placeholder="按工况逐项记录：条件 → 现象 → 原因。"></textarea><div class="word-count">{{ (answers[field.id]||'').length }} / 6000</div></template>
              </section>
            </fieldset>
            <div class="submit-row"><p>{{ draftMessage }}<br><small>记录与论述由教师评阅；自动核对结果不代表实验现象已得到验证。</small></p><button type="submit" class="primary-button" :disabled="submitting">{{ submitting?'正在保存…':'提交作答 →' }}</button></div>
          </form>
          <Transition name="swjtu-fade">
            <section v-if="result" class="feedback" aria-live="polite" ref="feedbackPanel"><h3>作答已保存 · {{ result.result.status==='pending_review'?'等待教师评阅':'评阅完成' }}</h3><p v-if="result.result.automatic_max">客观项 {{ result.result.automatic_score }} / {{ result.result.automatic_max }} 分<span v-if="result.result.status==='pending_review'">；论述部分尚未计分。</span></p><p v-else>本题为记录与论述题，保存成功后由教师评阅，不自动判定正确或错误。</p><div v-for="item in result.result.feedback" :key="item.id" :class="['feedback-item',item.status]"><strong>{{ item.status==='correct'?'✓':item.status==='incorrect'?'需调整':item.status==='partial'?'部分得分':'待评阅' }} · <Notation :text="item.label"/></strong><template v-if="item.status!=='pending_review'"><p v-for="error in item.errors" :key="error"><Notation :text="error"/></p><p>参考填写：<Notation :text="Array.isArray(item.expected)?item.expected.join(' → '):item.expected" :runs="item.expected_runs"/></p><p><Notation :text="item.explanation"/></p><button v-if="item.status==='incorrect'" @click="locateField(item.id)">回到本栏修改 ↑</button></template><template v-else><p>{{ item.message }}</p><p v-if="item.explanation" class="manual-reference"><Notation :text="item.explanation"/></p><ul><li v-for="point in item.criteria" :key="point">{{ point }}</li></ul></template></div></section>
          </Transition>
          <details v-if="canReview" class="source-note"><summary>命题与参考依据（管理端）</summary><p>{{ question.topic_info.report }} · {{ question.source_section }}</p></details>
        </article>
      </Transition>
      <el-empty v-if="!loading&&!questions.length" description="专题尚未导入"/>
    </section>
  </main>
</template>
<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import ClassicStationCanvas from '@/components/ClassicExam/ClassicStationCanvas.vue'
import TheorySimulationConsole from '@/features/simulationConsole/TheorySimulationConsole.vue'
import Notation from '@/components/RailwayNotation.vue'
import { topology } from '@/domain/classicStation'
import { getLabQuestions,getLabQuestion,getLabAttempts,submitLabAnswer } from '@/api/labTopics'

const route=useRoute(),router=useRouter(),user=useUserStore()
const questions=ref([]),question=ref(null),attempts=ref([]),answers=ref({})
const topicId=ref(1),selectedKey=ref(''),loading=ref(false),submitting=ref(false),notice=ref(''),result=ref(null),focus=ref(null),feedbackPanel=ref(null),draftMessage=ref('草稿保存在本机，提交后保存到项目数据库。')
const questionDirectoryOpen=ref(false)
const emptyDiagram={route_buttons:[],switches:{},hostile_signals:[],track_sections:[]}
const canReview=computed(()=>['teacher','admin'].includes(user.role))
const topics=computed(()=>[...new Map(questions.value.map(q=>[q.topic,q.topic_info])).values()])
const activeTopic=computed(()=>topics.value.find(t=>t.id===topicId.value))
const topicQuestions=computed(()=>questions.value.filter(q=>q.topic===topicId.value))
const currentQuestionIndex=computed(()=>topicQuestions.value.findIndex(q=>q.key===selectedKey.value))
const deviceDescription=computed(()=>{
  const s=topology.signals.find(s=>s.name===focus.value?.code)
  if(s)return `${s.type}信号机 · ${s.track}股道`
  const w=topology.switches.find(w=>w.id===focus.value?.code)
  if(w)return `${w.type} · 连接${w.connects.join('与')}股道`
  const section=topology.sections.find(s=>s.name===focus.value?.code)
  return section?`轨道区段 · ${section.track}股道`:'原图参考设备'
})
let requestId=0, revision=0, initializing=false
function draftKey(q=question.value){return `srtp_lab_${user.user?.id}_${q?.key}_${q?.fingerprint}`}
function inspect(kind,code){focus.value={kind,code}}
function saveDraft(){if(!question.value||initializing)return;try{localStorage.setItem(draftKey(),JSON.stringify(answers.value));draftMessage.value='草稿已保存到本机。'}catch{draftMessage.value='本机草稿保存失败，请及时提交。'}}
watch(answers,()=>{if(initializing)return;revision++;result.value=null;saveDraft()},{deep:true,flush:'sync'})
function chooseTopic(id){if(submitting.value)return;topicId.value=id;questionDirectoryOpen.value=false;const q=questions.value.find(q=>q.topic===id);if(q)chooseQuestion(q.key)}
function stepQuestion(delta){const target=topicQuestions.value[currentQuestionIndex.value+delta];if(target)chooseQuestion(target.key)}
async function chooseQuestion(key,updateUrl=true){
  if(submitting.value)return
  saveDraft(); const current=++requestId; loading.value=true;notice.value='';result.value=null;focus.value=null;question.value=null
  try{const q=await getLabQuestion(key);if(current!==requestId)return
    initializing=true;question.value=q;selectedKey.value=key;topicId.value=q.topic
    let draft=null;try{draft=JSON.parse(localStorage.getItem(draftKey(q)))}catch{}
    answers.value=Object.fromEntries(q.fields.map(f=>[f.id,draft?.[f.id]??(f.kind==='multi'?[]:f.kind==='order'?[...f.options]:'')]))
    initializing=false;revision++;draftMessage.value=draft?'已恢复本题草稿。':'草稿保存在本机，提交后保存到项目数据库。'
    if(updateUrl)router.replace({query:{q:key}})
  }catch(e){if(current===requestId)notice.value=message(e,'题目加载失败，可刷新重试。')}
  finally{if(current===requestId)loading.value=false;initializing=false}
}
function move(id,index,offset){const values=[...answers.value[id]];[values[index],values[index+offset]]=[values[index+offset],values[index]];answers.value[id]=values}
function message(e,fallback){const detail=e.response?.data?.detail;return typeof detail==='string'?detail:fallback}
async function submit(){
  if(!question.value||submitting.value)return
  const missing=question.value.fields.find(f=>Array.isArray(answers.value[f.id])?!answers.value[f.id].length:!String(answers.value[f.id]??'').trim())
  if(missing){notice.value='请完成全部答题栏后提交。';locateField(missing.id);return}
  const q=question.value,snapshot=JSON.parse(JSON.stringify(answers.value)),rev=revision
  submitting.value=true;notice.value=''
  try{const response=await submitLabAnswer(q.key,{fingerprint:q.fingerprint,answers:snapshot});attempts.value.unshift(response)
    if(rev===revision&&question.value?.key===q.key){result.value=response;await nextTick();feedbackPanel.value?.scrollIntoView({behavior:'smooth',block:'start'})}
  }catch(e){notice.value=message(e,'提交失败，答案已保留，可重试。')}
  finally{submitting.value=false}
}
function locateField(id){document.getElementById(`field-${id}`)?.scrollIntoView({behavior:'smooth',block:'center'});document.getElementById(`answer-${id}`)?.focus({preventScroll:true})}
watch(()=>route.query.q,key=>{if(typeof key==='string'&&key!==selectedKey.value&&!submitting.value&&questions.value.some(q=>q.key===key))chooseQuestion(key,false)})
onMounted(async()=>{loading.value=true;try{const data=await Promise.all([getLabQuestions(),getLabAttempts()]);questions.value=data[0];attempts.value=data[1];const key=questions.value.find(q=>q.key===route.query.q)?.key||questions.value[0]?.key;if(key)await chooseQuestion(key)}catch(e){notice.value=message(e,'专题加载失败，可刷新重试。')}finally{loading.value=false}})
</script>

<style scoped>
.manual-reference{white-space:pre-line;overflow-wrap:anywhere;line-height:1.9}
.lab-page{width:100%;margin:0;color:var(--swjtu-ink)}
.lab-heading{display:flex;justify-content:space-between;gap:20px;align-items:center;margin-bottom:16px}
.lab-heading h1{font-size:var(--swjtu-text-h1);font-weight:600;margin:0}
.heading-actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.lab-action-link{display:inline-flex;align-items:center;min-height:38px;padding:6px 13px;border:1px solid var(--swjtu-border-strong);border-radius:var(--swjtu-radius-sm);background:var(--swjtu-surface);color:var(--swjtu-cobalt);font-size:13.5px;transition:background var(--swjtu-dur-fast) var(--swjtu-ease-fast),border-color var(--swjtu-dur-fast) var(--swjtu-ease-fast)}
.lab-action-link:hover{background:var(--swjtu-tint);border-color:var(--swjtu-cobalt)}

.course-workspace{min-width:0}
.course-heading{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;padding:0 0 14px;border-bottom:1px solid var(--swjtu-border);margin-bottom:14px}
.course-label{font-size:12px;font-weight:600;color:var(--swjtu-cobalt);letter-spacing:0.06em}
.course-heading h2{font-size:21px;font-weight:600;margin:4px 0 0;color:var(--swjtu-ink)}
.course-heading p{font-size:14px;color:var(--swjtu-muted);line-height:1.75;margin:6px 0 0;max-width:60em}
.course-count{font-size:13px;color:var(--swjtu-muted);white-space:nowrap;font-variant-numeric:tabular-nums}

/* 三级紧凑题号导航栏：彻底消除平铺占半屏 */
.question-nav-bar{background:var(--swjtu-surface);border:1px solid var(--swjtu-border);border-radius:var(--swjtu-radius-lg);padding:12px 14px;margin-bottom:16px;box-shadow:var(--swjtu-shadow-xs)}
.question-strip-row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.question-index-pills{display:flex;align-items:center;gap:6px;flex-wrap:wrap;flex:1;min-width:0}
.q-pill{position:relative;display:inline-flex;align-items:center;justify-content:center;min-width:40px;min-height:36px;padding:4px 9px;border:1px solid var(--swjtu-border);border-radius:var(--swjtu-radius-sm);background:var(--swjtu-surface-soft);color:var(--swjtu-text);font-size:13px;font-weight:500;font-variant-numeric:tabular-nums;cursor:pointer;transition:background var(--swjtu-dur-fast) var(--swjtu-ease-fast),border-color var(--swjtu-dur-fast) var(--swjtu-ease-fast),color var(--swjtu-dur-fast) var(--swjtu-ease-fast)}
.q-pill:hover{border-color:var(--swjtu-cobalt);color:var(--swjtu-cobalt);background:var(--swjtu-tint-subtle)}
.q-pill.active{background:var(--swjtu-cobalt);border-color:var(--swjtu-cobalt);color:#ffffff;font-weight:600}
.q-pill.submitted:not(.active){background:var(--swjtu-success-bg);border-color:#a5d3bd;color:var(--swjtu-success)}
.q-pill-dot{position:absolute;top:4px;right:4px;width:6px;height:6px;border-radius:50%;background:var(--swjtu-success)}
.q-pill.active .q-pill-dot{background:#9cf0c8}

.question-strip-tools{display:flex;align-items:center;gap:8px;flex-shrink:0}
.q-step-btn,.q-drawer-toggle{min-height:36px;padding:6px 12px;border:1px solid var(--swjtu-border-strong);border-radius:var(--swjtu-radius-sm);background:var(--swjtu-surface);color:var(--swjtu-text);font-size:13px;cursor:pointer;transition:background var(--swjtu-dur-fast) var(--swjtu-ease-fast),border-color var(--swjtu-dur-fast) var(--swjtu-ease-fast),color var(--swjtu-dur-fast) var(--swjtu-ease-fast)}
.q-step-btn:hover:not(:disabled),.q-drawer-toggle:hover{border-color:var(--swjtu-cobalt);color:var(--swjtu-cobalt);background:var(--swjtu-tint-subtle)}
.q-step-btn:disabled{opacity:.45;cursor:not-allowed}
.q-drawer-toggle{color:var(--swjtu-cobalt);background:var(--swjtu-tint-subtle);border-color:#b8d2ea;font-weight:500}

.question-directory-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:8px;margin-top:12px;padding-top:12px;border-top:1px solid var(--swjtu-border-light);max-height:280px;overflow-y:auto}
.q-dir-item{display:flex;align-items:center;gap:10px;min-height:42px;padding:8px 12px;border:1px solid var(--swjtu-border);border-radius:var(--swjtu-radius-sm);background:var(--swjtu-surface);color:var(--swjtu-text);text-align:left;font-size:13.5px;cursor:pointer;transition:border-color var(--swjtu-dur-fast) var(--swjtu-ease-fast),background var(--swjtu-dur-fast) var(--swjtu-ease-fast)}
.q-dir-item:hover{border-color:var(--swjtu-cobalt);background:var(--swjtu-tint-subtle)}
.q-dir-item.active{border-color:var(--swjtu-cobalt);background:var(--swjtu-tint);color:var(--swjtu-navy);font-weight:600;box-shadow:inset 3px 0 0 var(--swjtu-cobalt)}
.q-dir-num{font-variant-numeric:tabular-nums;color:var(--swjtu-cobalt);font-weight:600;flex-shrink:0}
.q-dir-title{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.q-dir-item small{color:var(--swjtu-success);font-size:12px;flex-shrink:0}

.workspace{background:var(--swjtu-surface);border:1px solid var(--swjtu-border);border-top:3px solid var(--swjtu-cobalt);padding:24px 26px;border-radius:var(--swjtu-radius-lg);box-shadow:var(--swjtu-shadow-xs)}
.question-title{display:flex;justify-content:space-between;gap:20px;align-items:flex-start}
.question-title h2{font-size:21px;font-weight:600;margin:8px 0 0;color:var(--swjtu-ink)}
.tag{display:inline-block;font-size:12.5px;color:var(--swjtu-cobalt);background:var(--swjtu-tint);padding:3px 9px;border-radius:4px;font-weight:500}
.grading-label{font-size:13px;line-height:1.75;white-space:nowrap;color:var(--swjtu-muted);text-align:right;font-variant-numeric:tabular-nums}
.prompt{font-size:15.5px;line-height:1.9;color:var(--swjtu-text);margin:14px 0 16px}
.conditions{padding:14px 18px;background:#fdf8ee;border:1px solid #edd9b4;border-left:3px solid var(--swjtu-warning);border-radius:var(--swjtu-radius-md);margin-bottom:18px;font-size:14.5px;line-height:1.85;color:#735022}
.conditions p{margin:4px 0}
.standard-observation{border:1px solid var(--swjtu-border);border-radius:var(--swjtu-radius-md);overflow:hidden;margin:18px 0}
.standard-observation summary{padding:13px 16px;background:var(--swjtu-surface-soft);cursor:pointer;font-size:14.5px;font-weight:600;color:var(--swjtu-ink)}
.standard-observation summary span{font-size:12.5px;font-weight:400;color:var(--swjtu-muted);margin-left:12px}
.standard-observation :deep(.page-intro){display:none}
.standard-observation :deep(.console-shell){height:clamp(540px,64vh,820px)}
.standard-observation :deep(.console-shell:fullscreen),.standard-observation :deep(.console-shell.window-fullscreen){height:100dvh;min-height:0;width:100%}
.standard-observation :deep(.simulation-page){padding:0}
.diagram-wrap{margin:18px 0}
.device-readout{padding:10px 14px;border:1px solid var(--swjtu-border);background:var(--swjtu-surface-soft);border-radius:0 0 var(--swjtu-radius-sm) var(--swjtu-radius-sm);font-size:14px;color:var(--swjtu-text);min-height:40px}

.form-caption{display:flex;justify-content:space-between;gap:15px;align-items:baseline;margin-top:22px}
.form-caption h3{font-size:17px;font-weight:600;margin:0}
.answer-help{font-size:13px;color:var(--swjtu-muted)}
.answer-help summary{cursor:pointer;color:var(--swjtu-cobalt)}
.answer-help p{margin:6px 0;line-height:1.75}
.answer-form fieldset{padding:0;margin:0;border:0;min-width:0}
.answer-field{padding:18px 0;border-top:1px solid var(--swjtu-border-light);scroll-margin-top:24px}
.field-heading{display:flex;justify-content:space-between;gap:12px;margin-bottom:12px}
.field-heading label{font-size:15px;color:var(--swjtu-ink);line-height:1.75;font-weight:500}
.field-heading label>span:first-child{display:inline-block;text-align:center;min-width:22px;margin-right:9px;background:var(--swjtu-tint);color:var(--swjtu-cobalt);border-radius:4px;font-weight:600;font-size:13px}
.field-heading small{font-size:13px;color:var(--swjtu-muted);white-space:nowrap;line-height:2.2}
.choice-group{display:flex;flex-wrap:wrap;gap:10px}
.answer-field input[type=text],textarea{box-sizing:border-box;width:100%;border:1px solid var(--swjtu-border-strong);border-radius:var(--swjtu-radius-sm);padding:10px 13px;font:inherit;font-size:15px;color:var(--swjtu-ink);background:var(--swjtu-surface);line-height:1.8}
textarea{resize:vertical;min-height:104px}
.word-count{text-align:right;font-size:12.5px;color:var(--swjtu-muted);margin-top:5px}
.notation-preview{font-size:14.5px;color:var(--swjtu-cobalt);margin:8px 0 0}
.order-list{list-style:none;margin:0;padding:0;max-width:680px;display:grid;gap:7px}
.order-list li{display:flex;align-items:center;gap:12px;background:var(--swjtu-surface-soft);border:1px solid var(--swjtu-border);border-radius:var(--swjtu-radius-sm);padding:8px 12px;font-size:14.5px}
.order-list li>span:nth-child(2){flex:1}
.submit-row{border-top:1px solid var(--swjtu-border-light);padding-top:18px;display:flex;align-items:center;justify-content:space-between;gap:18px}
.submit-row p{font-size:14px;color:var(--swjtu-text);line-height:1.75;margin:0}
.submit-row small{color:var(--swjtu-muted)}
.primary-button{background:var(--swjtu-cobalt);border:1px solid var(--swjtu-cobalt);border-radius:var(--swjtu-radius-sm);color:#ffffff;padding:10px 24px;font-weight:600;white-space:nowrap;cursor:pointer}
.notice{background:var(--swjtu-danger-bg);border:1px solid #ecc0c1;border-radius:var(--swjtu-radius-md);padding:12px 15px;color:var(--swjtu-danger);font-size:14px;margin-bottom:14px}
.feedback{border-top:1px solid var(--swjtu-border);margin-top:24px;padding-top:18px;scroll-margin-top:20px}
.feedback>p{color:var(--swjtu-text);line-height:1.8;font-size:14.5px}
.feedback-item{border:1px solid var(--swjtu-border);border-left:3.5px solid var(--swjtu-cobalt);border-radius:var(--swjtu-radius-sm);background:var(--swjtu-surface-soft);padding:14px 16px;margin-top:10px;font-size:14.5px;line-height:1.85}
.feedback-item.correct{border-left-color:var(--swjtu-success);background:var(--swjtu-success-bg)}
.feedback-item.incorrect{border-left-color:var(--swjtu-warning);background:#fff9f2}
.feedback-item p{margin:6px 0;color:var(--swjtu-text)}
.feedback-item ul{color:var(--swjtu-muted);margin:6px 0;padding-left:20px}
.feedback-item button{font-size:13px;padding:5px 10px;border:1px solid var(--swjtu-border-strong);border-radius:var(--swjtu-radius-sm);background:#ffffff;color:var(--swjtu-cobalt);cursor:pointer}
.source-note{margin-top:20px;color:var(--swjtu-muted);font-size:13px;line-height:1.8}
.source-note summary{cursor:pointer}

@media(max-width:750px){
  .lab-heading{flex-direction:column;align-items:flex-start;gap:12px}
  .workspace{padding:16px}
  .question-title{flex-direction:column;gap:8px}
  .grading-label{text-align:left}
  .field-heading{flex-direction:column;gap:2px}
  .submit-row{align-items:stretch;flex-direction:column}
  .question-strip-tools{width:100%;justify-content:flex-end}
  .standard-observation summary span{display:block;margin:6px 0 0}
}
</style>
