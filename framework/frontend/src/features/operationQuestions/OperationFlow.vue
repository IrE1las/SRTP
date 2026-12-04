<template>
  <div class="op-flow">
    <router-link class="op-back" :to="backTo">← {{ backLabel }}</router-link>
    <header class="op-heading">
      <div>
        <h1>{{ title }}</h1>
        <p v-if="subtitle" class="op-muted">{{ subtitle }}</p>
      </div>
      <slot />
    </header>
    <ol class="op-stepper" aria-label="出题流程">
      <li :class="{ active: step === 0, done: step > 0 }"><span>01</span><strong>题目设置</strong></li>
      <li :class="{ active: step === 1, done: step > 1 }"><span>02</span><strong>录制答案</strong></li>
      <li :class="{ active: step === 2, done: step > 2 }"><span>03</span><strong>检查发布</strong></li>
    </ol>
  </div>
</template>
<script setup>
import './operation.css'
defineProps({ step: { type: Number, required: true }, title: { type: String, required: true }, subtitle: { type: String, default: '' }, backTo: { type: [String, Object], default: '/operations/manage' }, backLabel: { type: String, default: '操作题库' } })
</script>
<style scoped>
.op-stepper {
  list-style: none;
  margin: 0;
  padding: 12px 16px;
  display: flex;
  align-items: center;
  gap: 24px;
  background: var(--swjtu-surface);
  border: 1px solid var(--swjtu-border);
  border-radius: var(--swjtu-radius-md);
}
.op-stepper li {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  font-size: 14px;
  color: var(--swjtu-muted);
}
.op-stepper li + li::before {
  content: "—";
  color: var(--swjtu-border-strong);
  margin-right: 12px;
}
.op-stepper li span {
  display: inline-grid;
  place-items: center;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: #edf2f8;
  color: var(--swjtu-muted);
  font-size: 12px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.op-stepper li strong {
  font-weight: 500;
}
.op-stepper li.active {
  color: var(--swjtu-cobalt);
}
.op-stepper li.active span {
  background: var(--swjtu-cobalt);
  color: #ffffff;
}
.op-stepper li.active strong {
  font-weight: 600;
}
.op-stepper li.done {
  color: var(--swjtu-success);
}
.op-stepper li.done span {
  background: var(--swjtu-success-bg);
  color: var(--swjtu-success);
}
@media (max-width: 650px) {
  .op-stepper { gap: 10px; padding: 10px 12px; flex-wrap: wrap; }
  .op-stepper li + li::before { display: none; }
}
</style>
