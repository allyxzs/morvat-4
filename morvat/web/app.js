const SAMPLE = 'import subprocess\n\npassword = "morvat-demo-credential-123"\n\ndef restore(path):\n    try:\n        return eval(path)\n    except:\n        pass\n\ndef run_backup(command):\n    subprocess.run(command, shell=True)\n'

const $ = (selector) => document.querySelector(selector)
const code = $('#source-code')
const filePicker = $('#file-picker')
const lineNumbers = $('#line-numbers')
const byteCount = $('#char-count')
const scanButton = $('#scan-button')
const reportState = $('#report-state')
const reportContent = $('#report-content')
let activeReport = null
let activeFilter = 'all'

function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]))
}
function updateEditorMeta() {
  const lines = Math.max(1, code.value.split('\n').length)
  lineNumbers.innerHTML = Array.from({length:lines},(_,i)=>i+1).join('<br/>')
  const bytes = new Blob([code.value]).size
  byteCount.textContent = bytes.toLocaleString('pt-BR') + ' bytes · LIMITE 1 MB'
  $('#editor-status').textContent = code.value.trim() ? 'PRONTO PARA LEITURA' : 'EDITOR VAZIO'
  $('#scan-button').disabled = !code.value.trim() || bytes > 1_000_000
}
function setSample() {
  code.value = SAMPLE
  $('#file-name').textContent = 'amostra.py'
  updateEditorMeta()
}
function findingMarkup(item) {
  const labels = {critical:'CRÍTICO',high:'ALTO',medium:'MÉDIO',low:'BAIXO'}
  return '<article class="finding ' + esc(item.severity) + '"><div class="finding-top"><span class="severity ' + esc(item.severity) + '">' + (labels[item.severity] || 'SINAL') + '</span><span class="finding-line">LINHA ' + (Number(item.line) || 1) + '</span></div><strong>' + esc(item.title) + '</strong><p>' + esc(item.detail) + '</p>' + (item.snippet ? '<code>' + esc(item.snippet) + '</code>' : '') + '<span class="finding-category">' + esc(item.category) + '</span></article>'
}
function renderFindings() {
  if (!activeReport) return
  const list = activeReport.findings.filter(item => activeFilter === 'all' || item.severity === activeFilter)
  $('#finding-list').innerHTML = list.length ? list.map(findingMarkup).join('') : '<div class="no-findings">Nenhum sinal nesta categoria.</div>'
  $('#filter-all').textContent = activeReport.findings.length
}
function renderReport(report) {
  activeReport = report
  activeFilter = 'all'
  const score = Number(report.entropy_score) || 0
  const scoreNumber = $('#score-number')
  scoreNumber.textContent = score
  scoreNumber.className = score >= 70 ? 'critical-text' : score >= 40 ? 'high-text' : score >= 15 ? 'medium-text' : 'stable-text'
  const statusLabels = {critico:'CRÍTICO',alto:'ATENÇÃO',moderado:'OBSERVAR',estavel:'ESTÁVEL'}
  $('#score-badge').textContent = statusLabels[report.status] || 'CONCLUÍDO'
  $('#score-badge').className = 'score-badge ' + report.status
  $('#score-rail').style.width = String(score) + '%'
  $('#findings-total').textContent = report.findings.length
  $('#findings-caption').textContent = report.security_count ? report.security_count + ' sinais de segurança' : 'Leitura concluída'
  $('#security-total').textContent = report.security_count
  $('#syntax-state').textContent = report.valid_syntax ? 'Válida' : 'Inválida'
  $('#syntax-state').className = 'stat-number stat-text ' + (report.valid_syntax ? 'stable-text' : 'high-text')
  $('#code-stats').textContent = report.stats.lines + ' linhas · ' + report.stats.functions + ' funções · ' + report.stats.classes + ' classes'
  $('#report-title').textContent = report.findings.length ? report.findings.length + ' sinais encontrados' : 'Código em estado estável'
  $('#report-subtitle').textContent = report.target + ' · agora'
  $('#report-status').textContent = statusLabels[report.status] || 'CONCLUÍDO'
  $('#report-status').className = 'report-status ' + report.status
  $('#report-commentary').textContent = report.commentary
  reportState.classList.add('hidden')
  reportContent.classList.remove('hidden')
  document.querySelectorAll('.filter').forEach(button => button.classList.toggle('active', button.dataset.filter === 'all'))
  renderFindings()
  updateHistoryCount()
}
async function audit() {
  if (!code.value.trim()) return
  scanButton.disabled = true
  scanButton.classList.add('loading')
  scanButton.innerHTML = '<span class="spinner"></span> Lendo estrutura…'
  try {
    const response = await fetch('/api/audit', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({target:$('#file-name').textContent,source:code.value})})
    const data = await response.json()
    if (!response.ok) throw new Error(data.error || 'Falha ao analisar a amostra.')
    renderReport(data)
    $('#editor-status').textContent = 'AUTÓPSIA CONCLUÍDA'
  } catch(error) {
    reportState.classList.remove('hidden')
    reportContent.classList.add('hidden')
    reportState.innerHTML = '<div class="empty-sigil warning-sigil">!</div><strong>O ritual foi interrompido.</strong><p>' + esc(error.message) + '</p>'
  } finally {
    scanButton.classList.remove('loading')
    scanButton.innerHTML = '<span>✣</span> Iniciar autópsia <kbd>↵</kbd>'
    updateEditorMeta()
  }
}
async function updateHistoryCount() {
  try {
    const response = await fetch('/api/history')
    const data = await response.json()
    $('#history-count').textContent = data.items.length
  } catch {}
}
async function showHistory() {
  $('#scan-view').classList.add('hidden')
  $('#history-view').classList.remove('hidden')
  $('#crumb').textContent = 'CRIPTA'
  document.querySelectorAll('.nav-item').forEach(button => button.classList.toggle('active', button.dataset.view === 'history'))
  const target = $('#history-list')
  target.innerHTML = '<div class="history-empty">Consultando a cripta local…</div>'
  try {
    const response = await fetch('/api/history')
    const data = await response.json()
    if (!data.items.length) {
      target.innerHTML = '<div class="history-empty">Nenhuma auditoria salva ainda.</div>'
      return
    }
    target.innerHTML = data.items.map(item => '<article class="history-row"><span class="history-mark">✣</span><div><strong>' + esc(item.target) + '</strong><small>' + esc(item.timestamp.replace('T',' ').replace('+00:00',' UTC')) + '</small></div><span class="history-findings">' + item.findings_count + ' achados</span><b class="history-score">' + item.entropy_score + '<small>/100</small></b></article>').join('')
  } catch(error) {
    target.innerHTML = '<div class="history-empty">' + esc(error.message || 'Não foi possível ler o histórico.') + '</div>'
  }
}
function showScan() {
  $('#scan-view').classList.remove('hidden')
  $('#history-view').classList.add('hidden')
  $('#crumb').textContent = 'AUTÓPSIA'
  document.querySelectorAll('.nav-item').forEach(button => button.classList.toggle('active', button.dataset.view === 'scan'))
}

code.value = SAMPLE
updateEditorMeta()
scanButton.addEventListener('click', audit)
$('#sample-button').addEventListener('click', setSample)
code.addEventListener('input', updateEditorMeta)
code.addEventListener('scroll', () => { lineNumbers.scrollTop = code.scrollTop })
filePicker.addEventListener('change', async () => {
  const file = filePicker.files && filePicker.files[0]
  if (!file) return
  if (!file.name.toLowerCase().endsWith('.py')) { filePicker.value = ''; return alert('Escolha um arquivo Python com extensão .py.') }
  if (file.size > 1_000_000) { filePicker.value = ''; return alert('O arquivo ultrapassa o limite de 1 MB.') }
  code.value = await file.text()
  $('#file-name').textContent = file.name
  updateEditorMeta()
})
document.querySelectorAll('.filter').forEach(button => button.addEventListener('click', () => {
  activeFilter = button.dataset.filter || 'all'
  document.querySelectorAll('.filter').forEach(item => item.classList.toggle('active', item === button))
  renderFindings()
}))
document.querySelectorAll('.nav-item').forEach(button => button.addEventListener('click', () => button.dataset.view === 'history' ? showHistory() : showScan()))
$('#refresh-button').addEventListener('click', () => activeReport && renderFindings())
$('#history-refresh').addEventListener('click', showHistory)
$('#help-button').addEventListener('click', () => $('#help-dialog').showModal())
$('#close-help').addEventListener('click', () => $('#help-dialog').close())
$('#close-help-2').addEventListener('click', () => $('#help-dialog').close())
document.addEventListener('keydown', event => {
  if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) audit()
  if (event.code === 'Space' && event.target !== code && event.target.tagName !== 'BUTTON') { event.preventDefault(); audit() }
})
updateHistoryCount()
