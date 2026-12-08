const form = document.querySelector('#profile-form');
const fields = ['skills', 'interests', 'location'];
const results = document.querySelector('#results');
const statusText = document.querySelector('#status');

// Restore the profile saved in this browser, if there is one.
const savedProfile = JSON.parse(localStorage.getItem('jobfit-profile') || '{}');
fields.forEach(id => {
  document.getElementById(id).value = savedProfile[id] || '';
});

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, character => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[character]));
}

function showJobs(jobs) {
  if (jobs.length === 0) {
    results.innerHTML = '<div class="empty">No jobs match those criteria. Try another skill or location.</div>';
    return;
  }

  results.innerHTML = jobs.map(job => `
    <article class="card">
      <div class="card-header">
        <div>
          <h3>${escapeHtml(job.title)}</h3>
          <div class="company">${escapeHtml(job.company)} · ${escapeHtml(job.location)}</div>
        </div>
        <div class="score">${job.score}% match</div>
      </div>
      <div class="tags">
        <span class="tag">${escapeHtml(job.type)}</span>
        ${job.skills.map(skill => `<span class="tag">${escapeHtml(skill)}</span>`).join('')}
      </div>
      <p>${escapeHtml(job.description)}</p>
      <div class="why"><strong>Why it matched:</strong> ${job.reasons.map(escapeHtml).join(' · ')}</div>
    </article>
  `).join('');
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const profile = Object.fromEntries(fields.map(id => [id, document.getElementById(id).value]));
  localStorage.setItem('jobfit-profile', JSON.stringify(profile));
  statusText.textContent = 'Finding matches…';

  try {
    const response = await fetch('/api/match', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(profile)
    });
    if (!response.ok) throw new Error('The server could not calculate matches.');
    const data = await response.json();
    showJobs(data.jobs);
    statusText.textContent = `${data.jobs.length} matching jobs found.`;
  } catch (error) {
    statusText.textContent = `${error.message} Start the app using the README instructions.`;
  }
});

if (savedProfile.skills || savedProfile.interests || savedProfile.location) {
  form.requestSubmit();
}
