(() => {
  const $ = selector => document.querySelector(selector);
  const form = $('#feedback-form');
  const submit = form.querySelector('[type="submit"]');
  const list = $('#entries');
  const template = $('#entry-template');
  const filters = [...document.querySelectorAll('[data-filter]')];
  const labels = { piece: 'Piece request', feature: 'Feature request', comment: 'Comment' };
  const pendingVotes = new Set();
  let entries = [], category = 'all', sort = 'votes', hasMore = false;
  let ready = false, loading = false, posting = false, loadVersion = 0;
  let submission = null;
  let nextOffset = 0;

  function updateControls() {
    const busy = posting || pendingVotes.size > 0;
    filters.forEach(button => { button.disabled = busy; });
    $('#sort').disabled = busy;
    $('#load-more').disabled = busy || loading;
    submit.disabled = !ready || busy || loading;
    form.querySelectorAll('input, textarea, select').forEach(field => { field.disabled = posting; });
    list.querySelectorAll('.vote').forEach(button => { button.disabled = posting || loading || pendingVotes.has(button.dataset.id); });
  }

  async function request(method, body, query = '') {
    let response;
    try {
      response = await fetch(`/api/feedback/${query}`, {
        method, credentials: 'same-origin', cache: 'no-store',
        headers: body ? { 'Content-Type': 'application/json' } : {},
        body: body ? JSON.stringify(body) : undefined,
        signal: AbortSignal.timeout(15000),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || 'Something went wrong. Please try again.');
      return data;
    } catch (error) {
      if (!response || error instanceof SyntaxError) throw new Error('We couldn’t reach the feedback board. Please try again.');
      throw error;
    }
  }

  function status(message, error = false) {
    $('#form-status').textContent = message;
    $('#form-status').dataset.error = String(error);
    $('#form-status').hidden = !message;
  }

  function render() {
    const fragment = document.createDocumentFragment();
    for (const item of entries) {
      const node = template.content.firstElementChild.cloneNode(true);
      const [title, ...lines] = item.message.split('\n');
      node.dataset.id = item.id;
      node.querySelector('.entry-type').textContent = labels[item.category];
      node.querySelector('.entry-title').textContent = title;
      node.querySelector('.entry-title').tabIndex = -1;
      node.querySelector('.entry-body').textContent = lines.join('\n').trim();
      node.querySelector('.entry-body').hidden = !lines.join('').trim();
      node.querySelector('.entry-author').textContent = item.author;
      const date = new Date(item.created_at);
      const time = node.querySelector('time');
      time.dateTime = item.created_at;
      time.textContent = date.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
      const vote = node.querySelector('.vote');
      vote.dataset.id = item.id;
      vote.setAttribute('aria-pressed', String(item.voted));
      vote.setAttribute('aria-label', `${item.voted ? 'Remove your vote for' : 'Vote for'} ${title}`);
      vote.disabled = pendingVotes.has(item.id);
      vote.querySelector('.vote-count').textContent = item.votes;
      fragment.append(node);
    }
    list.replaceChildren(fragment);
    $('#empty-state').hidden = loading || entries.length > 0;
    $('#results-count').textContent = `${entries.length} ${entries.length === 1 ? 'note' : 'notes'} shown`;
    $('#load-more').hidden = !hasMore;
    updateControls();
  }

  async function load({ more = false } = {}) {
    if (posting || pendingVotes.size) return;
    const version = ++loadVersion;
    loading = true;
    list.setAttribute('aria-busy', 'true');
    $('#empty-state').hidden = true;
    $('#list-status').textContent = 'Loading the conversation…';
    $('#list-status').hidden = false;
    $('#retry').hidden = true;
    $('#load-more').disabled = true;
    updateControls();
    if (!more) { entries = []; hasMore = false; nextOffset = 0; render(); }
    try {
      const query = new URLSearchParams({ category, sort, offset: String(more ? nextOffset : 0) });
      const data = await request('GET', null, `?${query}`);
      if (version !== loadVersion) return;
      entries = more ? [...entries, ...data.items.filter(item => !entries.some(old => old.id === item.id))] : data.items;
      nextOffset = (more ? nextOffset : 0) + data.items.length;
      hasMore = data.has_more;
      ready = true;
      submit.disabled = posting;
      loading = false;
      $('#list-status').hidden = true;
      render();
    } catch (error) {
      if (version !== loadVersion) return;
      loading = false;
      $('#list-status').textContent = error.message;
      $('#retry').hidden = false;
      $('#retry').onclick = () => load({ more });
      updateControls();
    } finally {
      if (version === loadVersion) list.setAttribute('aria-busy', 'false');
    }
  }

  filters.forEach(button => button.addEventListener('click', () => {
    category = button.dataset.filter;
    filters.forEach(filter => filter.setAttribute('aria-pressed', String(filter === button)));
    load();
  }));
  $('#sort').addEventListener('change', event => { sort = event.target.value; load(); });
  $('#load-more').addEventListener('click', () => load({ more: true }));

  list.addEventListener('click', async event => {
    const button = event.target.closest('.vote');
    if (!button || posting || loading || pendingVotes.has(button.dataset.id)) return;
    const item = entries.find(entry => entry.id === button.dataset.id);
    if (!item) return;
    pendingVotes.add(item.id);
    updateControls();
    button.disabled = true;
    try {
      const data = await request('PUT', { id: item.id, active: !item.voted });
      entries = entries.map(entry => entry.id === item.id ? data.item : entry);
      // Keep the clicked note in place; the next list load applies the current ranking.
      status(data.item.voted ? 'Your vote is counted.' : 'Your vote has been removed.');
    } catch (error) { status(error.message, true); }
    finally {
      pendingVotes.delete(item.id);
      const retainedFocus = document.activeElement === button || document.activeElement === document.body;
      render();
      if (retainedFocus) list.querySelector(`[data-id="${item.id}"] .vote`)?.focus({ preventScroll: true });
    }
  });

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!ready || posting || loading || pendingVotes.size || !form.reportValidity()) return;
    const values = { author: $('#name').value.trim(), category: $('#type').value, message: $('#message').value.trim() };
    if (!values.message) { $('#message').focus(); status('Add a few words before sharing.', true); return; }
    // A retry of the same message reuses its ID, including after a lost response.
    const signature = JSON.stringify(values);
    if (submission?.signature !== signature) submission = { signature, id: crypto.randomUUID() };
    posting = true;
    updateControls();
    submit.disabled = true;
    submit.textContent = 'Adding your voice…';
    status('');
    try {
      const { item } = await request('POST', { ...values, id: submission.id });
      ++loadVersion; // A list request started before this submission must not erase it.
      loading = false;
      category = 'all'; sort = 'newest';
      filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
      $('#sort').value = sort;
      // Read the canonical list, but retain the saved note if that read fails.
      entries = [item]; hasMore = false; nextOffset = 1;
      render();
      try {
        const data = await request('GET', null, '?category=all&sort=newest');
        entries = data.items; hasMore = data.has_more; nextOffset = data.items.length;
      } catch { /* The successful submission is already on screen. */ }
      list.setAttribute('aria-busy', 'false');
      $('#list-status').hidden = true;
      $('#retry').hidden = true;
      render();
      form.reset(); submission = null;
      status('Your note is on the board. Thanks for sharing.');
      const heading = list.querySelector(`[data-id="${item.id}"] .entry-title`);
      heading?.focus({ preventScroll: true });
      heading?.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
    } catch (error) { status(error.message, true); }
    finally { posting = false; submit.disabled = !ready; submit.textContent = 'Add my voice'; updateControls(); }
  });

  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible' && ready && !loading && !posting && !pendingVotes.size) load();
  });
  load();
})();
