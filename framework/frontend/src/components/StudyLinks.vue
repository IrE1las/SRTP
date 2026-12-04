<template>
  <section class="study-links" aria-label="学习入口">
    <router-link to="/student/chapter-bank">
      <div class="study-link-head">
        <span class="study-link-num">01</span>
        <strong>客观题库</strong>
      </div>
      <span class="study-link-en">CHAPTER BANK</span>
      <span class="study-link-desc">按章练习 · 全部题目与答对记录</span>
    </router-link>
    <router-link to="/student/lab-topics">
      <div class="study-link-head">
        <span class="study-link-num">02</span>
        <strong>实验专题</strong>
      </div>
      <span class="study-link-en">LAB TOPICS</span>
      <span class="study-link-desc">专题 01–06 · 站场观察与联锁表</span>
    </router-link>
    <router-link to="/student/simulation-console">
      <div class="study-link-head">
        <span class="study-link-num">03</span>
        <strong>仿真操作台</strong>
      </div>
      <span class="study-link-en">SIMULATION CONSOLE</span>
      <span class="study-link-desc">标准站行车、道岔与故障仿真</span>
    </router-link>
  </section>
</template>
<style scoped>
.study-links {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  margin-top: 22px;
}
.study-links a {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 22px 24px;
  background: var(--swjtu-surface);
  border: 1px solid var(--swjtu-border);
  border-top: 3px solid var(--swjtu-cobalt);
  border-radius: var(--swjtu-radius-lg);
  box-shadow: var(--swjtu-shadow-xs);
  transition: transform var(--swjtu-dur-base) var(--swjtu-ease-base),
              border-color var(--swjtu-dur-fast) var(--swjtu-ease-fast),
              box-shadow var(--swjtu-dur-base) var(--swjtu-ease-base);
}
.study-link-head {
  display: flex;
  align-items: center;
  gap: 10px;
}
.study-link-num {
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
.study-links strong {
  font-size: 18px;
  font-weight: 600;
  color: var(--swjtu-ink);
}
.study-link-en {
  font-size: 11.5px;
  font-weight: 500;
  letter-spacing: 0.1em;
  color: var(--swjtu-muted);
}
.study-link-desc {
  margin-top: 4px;
  font-size: 13.5px;
  line-height: 1.65;
  color: var(--swjtu-text);
}
.study-links a:hover {
  transform: translateY(-2px);
  border-color: var(--swjtu-cobalt);
  box-shadow: var(--swjtu-shadow-md);
}
@media (max-width: 780px) {
  .study-links { grid-template-columns: 1fr; gap: 12px; }
  .study-links a { padding: 18px 20px; }
}
</style>
