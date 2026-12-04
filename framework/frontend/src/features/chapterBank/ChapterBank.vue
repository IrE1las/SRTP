<template>
  <main class="chapter-bank" :class="{ 'has-floating-tutor': chapterId }">
    <header class="bank-heading">
      <div>
        <h1>客观题库</h1>
      </div>
      <router-link v-if="chapterId" class="outline-link" to="/student/chapter-bank">← 返回章节总览</router-link>
    </header>

    <nav class="swjtu-tabs bank-view-tabs" aria-label="客观题库视图">
      <router-link
        class="swjtu-tabs__item"
        :class="{ 'is-active': true }"
        to="/student/chapter-bank"
      >
        章节练习
        <span v-if="chapters.length" class="swjtu-tabs__badge">{{ chapters.length }} 章</span>
      </router-link>
      <router-link class="swjtu-tabs__item" to="/student/chapter-bank/all">
        全部题目表格
        <span v-if="totals.total" class="swjtu-tabs__badge">{{ totals.total }}</span>
      </router-link>
    </nav>

    <div v-if="chaptersError" class="bank-error" role="alert">
      {{ chaptersError }}<button @click="loadChapters">重新加载目录</button>
    </div>

    <Transition name="swjtu-tab" mode="out-in">
      <div v-if="!chapterId" key="directory">
        <section class="overview-strip" aria-label="我的学习进度">
          <div>
            <strong>{{ totals.total }}</strong><span>题可练习</span>
          </div>
          <div>
            <strong>{{ totals.attempted }}</strong><span>题已作答</span>
          </div>
          <div>
            <strong>{{ totals.correct }}</strong><span>题曾做对</span>
          </div>
        </section>

        <section
          v-if="chaptersLoading && !chapters.length"
          class="chapter-grid"
          aria-label="正在加载章节目录"
          aria-busy="true"
        >
          <div v-for="n in 6" :key="n" class="swjtu-skeleton-card">
            <div class="swjtu-skeleton-line swjtu-skeleton-line--short"></div>
            <div class="swjtu-skeleton-line swjtu-skeleton-line--title"></div>
            <div class="swjtu-skeleton-line"></div>
          </div>
        </section>

        <section
          v-else
          v-loading="chaptersLoading"
          class="chapter-grid"
          aria-label="章节目录"
          :aria-busy="chaptersLoading"
        >
          <article
            v-for="chapter in chapters"
            :key="chapter.id"
            class="chapter-card"
          >
            <router-link class="chapter-main-link" :to="chapterPath(chapter.id)">
              <div class="card-top">
                <span>第 {{ chapter.id }} 章</span>
                <span>{{ chapter.available }} 题</span>
              </div>
              <h2>{{ chapter.title }}</h2>
              <progress
                :value="chapter.attempted"
                :max="chapter.available || 1"
                :aria-label="`第 ${chapter.id} 章作答进度`"
              ></progress>
              <div class="card-progress">
                <span>已作答 {{ chapter.attempted || 0 }} / {{ chapter.available }}</span>
                <span>曾做对 {{ chapter.ever_correct || 0 }} 题</span>
              </div>
              <div class="card-bottom">
                <span>{{ chapter.attempted ? '继续练习' : '开始练习' }}</span>
                <span aria-hidden="true">→</span>
              </div>
            </router-link>
            <router-link class="marked-entry" :to="chapterPath(chapter.id, true)">
              ☆ 标记复习<span>{{ chapter.bookmarked }} 题</span>
            </router-link>
          </article>
        </section>

        <el-empty
          v-if="!chaptersLoading && !chaptersError && !chapters.length"
          description="暂无章节资料"
        />
      </div>

      <div v-else key="practice" class="chapter-practice-wrap">
        <nav class="swjtu-topic-bar" aria-label="切换章节">
          <router-link
            v-for="chapter in chapters"
            :key="chapter.id"
            :to="chapterPath(chapter.id)"
            class="swjtu-topic-bar__item"
            :class="{ 'is-active': String(chapter.id) === chapterId }"
            :aria-current="String(chapter.id) === chapterId ? 'page' : undefined"
            :title="`第 ${chapter.id} 章 ${chapter.title}`"
          >
            <span class="swjtu-topic-bar__num">{{ String(chapter.id).padStart(2, '0') }}</span>
            <span class="swjtu-topic-bar__text">
              <span class="swjtu-topic-bar__title">{{ chapter.title }}</span>
              <span class="swjtu-topic-bar__sub">{{ chapter.attempted || 0 }} / {{ chapter.available }} 已作答</span>
            </span>
          </router-link>
        </nav>

        <div class="study-layout">
          <section class="study-main" :aria-busy="loading">
            <header class="chapter-heading">
              <div>
                <span>第 {{ chapterId }} 章</span>
                <h2>{{ currentChapter?.title || '章节练习' }}</h2>
              </div>
              <div class="chapter-progress">
                <span>共 <b>{{ stats.total }}</b> 题</span>
                <span>已作答 <b>{{ stats.attempted }}</b></span>
                <span>曾做对 <b>{{ stats.correct }}</b></span>
                <span>已标记 <b>{{ stats.marked }}</b></span>
              </div>
            </header>

            <section class="study-toolbar" aria-label="筛选本章题目">
              <div class="swjtu-segmented progress-tabs" role="group" aria-label="按学习状态筛选">
                <button
                  v-for="tab in progressTabs"
                  :key="tab.value"
                  type="button"
                  class="swjtu-segmented__item"
                  :class="{ 'is-active': filters.progress === tab.value }"
                  :aria-pressed="filters.progress === tab.value"
                  @click="applyFilters({ progress: tab.value })"
                >
                  {{ tab.label }}
                </button>
              </div>
              <div class="search-row">
                <label>
                  <span class="sr-only">按题型筛选</span>
                  <select
                    :value="filters.kind"
                    @change="applyFilters({ kind: $event.target.value })"
                  >
                    <option value="">全部题型</option>
                    <option
                      v-for="kind in kinds"
                      :key="kind.value"
                      :value="kind.value"
                    >
                      {{ kind.label }}
                    </option>
                  </select>
                </label>
                <label class="question-search">
                  <span class="sr-only">搜索本章题目</span>
                  <input
                    :value="filters.search"
                    type="search"
                    placeholder="搜索本章题干或题号"
                    maxlength="150"
                    @input="applyFilters({ search: $event.target.value })"
                  />
                </label>
                <span class="filter-count">{{ filtered.length }} 题</span>
              </div>
            </section>

            <div v-if="error" class="bank-error" role="alert">
              {{ error }}<button @click="study.load()">重试加载</button>
            </div>

            <div v-if="loading" class="swjtu-skeleton-card" role="status" aria-label="正在加载本章题目">
              <div class="swjtu-skeleton-line swjtu-skeleton-line--short"></div>
              <div class="swjtu-skeleton-line swjtu-skeleton-line--title"></div>
              <div class="swjtu-skeleton-line"></div>
              <div class="swjtu-skeleton-line"></div>
            </div>

            <div v-else-if="!filtered.length && !error" class="empty-panel">
              <h3>{{ entries.length ? '没有符合条件的题目' : '本章暂无可练习题目' }}</h3>
              <p v-if="filters.progress === 'marked'">暂无已标记题目，可在题目右上角点击“标记”加入复习列表。</p>
              <button
                v-if="entries.length"
                @click="applyFilters({ kind: '', progress: '', search: '' })"
              >
                查看本章全部题目
              </button>
            </div>

            <div v-else-if="current" class="question-stage">
              <Transition name="swjtu-tab" mode="out-in">
                <StudyQuestion
                  :key="current.question.id"
                  :entry="current"
                  :number="entries.indexOf(current) + 1"
                  @submit="study.submit"
                  @bookmark="study.toggleBookmark"
                  @retry="study.retry"
                />
              </Transition>
            </div>

            <nav
              v-if="current && !loading"
              class="practice-nav"
              aria-label="切换练习题目"
            >
              <button :disabled="currentIndex <= 0" @click="study.move(-1)">← 上一题</button>
              <span>{{ currentIndex + 1 }} / {{ filtered.length }}</span>
              <button :disabled="currentIndex >= filtered.length - 1" @click="study.move(1)">下一题 →</button>
            </nav>
          </section>

          <aside
            ref="questionNavigation"
            class="answer-sidebar"
            aria-label="本章题目导航"
          >
            <div class="answer-card" :class="{ expanded: navigationOpen }">
              <h2>
                题目导航 <span>{{ filtered.length }} 题</span>
                <button
                  class="mobile-nav-toggle"
                  :aria-expanded="navigationOpen"
                  aria-controls="chapter-number-grid"
                  @click="navigationOpen = !navigationOpen"
                >
                  {{ navigationOpen ? '收起' : '展开' }}
                </button>
              </h2>
              <div class="legend">
                <span><i></i>未作答</span>
                <span><i class="draft"></i>有草稿</span>
                <span><i class="wrong"></i>尚未做对</span>
                <span><i class="correct"></i>曾做对</span>
              </div>
              <nav
                id="chapter-number-grid"
                class="number-grid"
                aria-label="选择题号"
              >
                <button
                  v-for="entry in filtered"
                  :key="entry.question.id"
                  :class="[
                    numberClass(entry),
                    {
                      selected: current?.question.id === entry.question.id,
                      marked: entry.marked,
                    },
                  ]"
                  :aria-label="`第 ${entries.indexOf(entry) + 1} 题，${studyState(entry)}${entry.marked ? '，已标记' : ''}`"
                  :aria-current="current?.question.id === entry.question.id ? 'true' : undefined"
                  @click="jump(entry.question.id)"
                >
                  {{ entries.indexOf(entry) + 1 }}<span v-if="entry.marked" aria-hidden="true">★</span>
                </button>
              </nav>
            </div>
          </aside>
        </div>
      </div>
    </Transition>

    <ChapterAiTutor
      v-if="chapterId"
      :attempt-id="current?.attempt?.submitted ? current.attempt.id : ''"
      :question-label="
        current
          ? `第${chapterId}章 第${entries.indexOf(current) + 1}题`
          : `第${chapterId}章`
      "
      :question-stem="current?.question.stem || ''"
      :question-loading="loading"
      :navigation-anchor="questionNavigation"
    />
  </main>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import request from '@/utils/request'
import StudyQuestion from './StudyQuestion.vue'
import ChapterAiTutor from './ChapterAiTutor.vue'
import { createChapterStudy, hasDraft, studyState } from './useChapterStudy.js'
import { errorText, QUESTION_KINDS } from './presentation.js'
const route = useRoute()
const chapterId = computed(() => String(route.params.chapterId || ''))
const chapters = ref([]),
  chaptersLoading = ref(false),
  chaptersError = ref('')
const navigationOpen = ref(false)
const questionNavigation = ref(null)
let chapterRequest = 0
const currentChapter = computed(() =>
  chapters.value.find((chapter) => String(chapter.id) === chapterId.value),
)
const totals = computed(() =>
  chapters.value.reduce(
    (sum, c) => ({
      total: sum.total + (c.available || 0),
      attempted: sum.attempted + (c.attempted || 0),
      correct: sum.correct + (c.ever_correct || 0),
    }),
    { total: 0, attempted: 0, correct: 0 },
  ),
)
const chapterPath = (id, marked = false) => ({
  path: `/student/chapter-bank/${id}`,
  query: marked ? { marked: '1' } : {},
})
const study = createChapterStudy({
  get: (...args) => request.get(...args),
  post: (...args) => request.post(...args),
  put: (...args) => request.put(...args),
  onProgressChange: loadChapters,
})
const {
  entries,
  filtered,
  current,
  filters,
  loading,
  error,
  stats,
  applyFilters,
} = study
const currentIndex = computed(() => filtered.value.indexOf(current.value))
const kinds = QUESTION_KINDS.filter((kind) =>
  ['choice', 'multi', 'true_false', 'cell'].includes(kind.value),
)
const progressTabs = [
  { value: '', label: '全部题目' },
  { value: 'unanswered', label: '未作答' },
  { value: 'not_correct', label: '尚未做对' },
  { value: 'correct', label: '曾做对' },
  { value: 'marked', label: '已标记' },
]
function numberClass(entry) {
  if (entry.ever_correct) return 'correct'
  if (entry.attempted) return 'wrong'
  return !entry.attempt?.submitted && hasDraft(entry.draft) ? 'draft' : ''
}
async function jump(id) {
  study.select(id)
  await nextTick()
  const element = document.getElementById(`study-question-${id}`)
  element?.scrollIntoView({ behavior: 'instant', block: 'start' })
  element?.focus({ preventScroll: true })
}
async function loadChapters() {
  const serial = ++chapterRequest
  chaptersLoading.value = true
  chaptersError.value = ''
  try {
    const result = await request.get('/chapter-bank/practice/chapters')
    if (serial === chapterRequest)
      chapters.value = Array.isArray(result) ? result : []
  } catch (failure) {
    if (serial === chapterRequest)
      chaptersError.value = errorText(failure, '目录加载失败，请重试。')
  } finally {
    if (serial === chapterRequest) chaptersLoading.value = false
  }
}
watch(
  [chapterId, () => route.query.marked],
  ([id, marked]) => study.setChapter(id, marked === '1'),
  { immediate: true },
)
loadChapters()
onBeforeUnmount(() => {
  chapterRequest++
  study.dispose()
})
</script>

<style scoped src="./study.css"></style>
