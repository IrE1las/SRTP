<template>
  <section class="study-links" aria-label="学习入口">
    <router-link to="/student/chapter-bank">
      <span class="study-link-code">01 · CHAPTER BANK</span>
      <strong>客观题库</strong>
      <span>按章练习 · 全部题目与答对记录</span>
    </router-link>
    <router-link to="/student/lab-topics">
      <span class="study-link-code">02 · LAB TOPICS</span>
      <strong>实验专题</strong>
      <span>专题 01–06 · 站场观察与联锁表</span>
    </router-link>
    <router-link to="/student/simulation-console">
      <span class="study-link-code">03 · SIMULATION CONSOLE</span>
      <strong>仿真操作台</strong>
      <span>标准站行车、道岔与故障仿真</span>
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
  gap: 8px;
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
.study-link-code {
  font-size: 11.5px;
  font-weight: 600;
  letter-spacing: 0.1em;
  color: var(--swjtu-cobalt);
}
.study-links strong {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: var(--swjtu-ink);
}
.study-links span:last-child {
  font-size: 13.5px;
  line-height: 1.65;
  color: var(--swjtu-muted);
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
