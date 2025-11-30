const analyzeBtn = document.getElementById('analyzeBtn');
const suggestBtn = document.getElementById('suggestBtn');
const tasksInput = document.getElementById('tasksInput');
const resultsDiv = document.getElementById('results');
const strategySel = document.getElementById('strategy');

const API_BASE = '/api/';

function renderResults(items) {
  resultsDiv.innerHTML = '';
  if(!items || items.length===0){
    resultsDiv.innerHTML = '<p>No results</p>';
    return;
  }
  items.forEach(it => {
    const score = it._score ?? 0;
    let band = 'priority-low';
    if(score >= 10) band = 'priority-high';
    else if(score >= 4) band = 'priority-medium';
    const div = document.createElement('div');
    div.className = `task-card ${band}`;
    div.innerHTML = `
      <strong>${escapeHtml(it.title || 'Untitled')}</strong>
      <div class="meta">${escapeHtml(it.due_date || 'no due date')} • ${escapeHtml((it.estimated_hours||0)+'h')} • importance ${escapeHtml(String(it.importance||0))} • score ${score}</div>
      <small class="explain">${escapeHtml(it._explanation || '')}</small>
    `;
    resultsDiv.appendChild(div);
  });
}

function escapeHtml(s){
  if(!s) return '';
  return String(s)
    .replaceAll('&','&amp;')
    .replaceAll('<','&lt;')
    .replaceAll('>','&gt;');
}

async function callAnalyze(tasks){
  const resp = await fetch(API_BASE + 'analyze/', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({tasks})
  });
  if(!resp.ok){
    const txt = await resp.text();
    throw new Error(txt || 'Server error');
  }
  return resp.json();
}

analyzeBtn.addEventListener('click', async ()=>{
  let tasks;
  try {
    tasks = JSON.parse(tasksInput.value);
    if(!Array.isArray(tasks)) throw new Error('Top-level must be an array');
  } catch (e) {
    alert('Invalid JSON input: ' + e.message);
    return;
  }

  try {
    const data = await callAnalyze(tasks);
    let results = data.results || [];
    const strat = strategySel.value;
    if(strat === 'fastest'){
      results.sort((a,b)=> (a.estimated_hours||0) - (b.estimated_hours||0));
    } else if(strat === 'deadline'){
      results.sort((a,b)=>{
        const da = a.due_date ? new Date(a.due_date) : new Date(8640000000000000);
        const db = b.due_date ? new Date(b.due_date) : new Date(8640000000000000);
        return da - db;
      });
    }
    renderResults(results);
  } catch (err) {
    alert('Error: ' + err.message);
  }
});

suggestBtn.addEventListener('click', async ()=>{
  let tasks;
  try {
    tasks = JSON.parse(tasksInput.value);
    if(!Array.isArray(tasks)) throw new Error('Top-level must be an array');
  } catch (e) {
    alert('Invalid JSON input: ' + e.message);
    return;
  }

  try {
    const resp = await fetch(API_BASE + 'suggest/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({tasks})
    });
    const data = await resp.json();
    renderResults(data.top || []);
    if(data.suggestion){
      const pre = document.createElement('pre');
      pre.textContent = data.suggestion;
      resultsDiv.appendChild(pre);
    }
  } catch (err) {
    alert('Error: ' + err.message);
  }
});
