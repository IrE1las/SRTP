export const QUESTION_KINDS = [
  { value: 'objective', label: '客观全部' },
  { value: 'choice', label: '单选题' },
  { value: 'multi', label: '多选题' },
  { value: 'cell', label: '填空题' },
  { value: 'true_false', label: '判断题' },
  { value: 'essay', label: '主观备选' },
]

export function kindLabel(value) {
  return QUESTION_KINDS.find(kind => kind.value === value)?.label || '其他题型'
}

export function errorText(error, fallback) {
  const detail = error?.response?.data?.detail
  return typeof detail === 'string' ? detail : fallback
}
