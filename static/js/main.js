const api = '/api/todos';

async function fetchTodos() {
  const res = await fetch(api);
  const todos = await res.json();
  const list = document.getElementById('todo-list');
  list.innerHTML = '';
  todos.forEach(t => {
    const li = document.createElement('li');

    const span = document.createElement('span');
    span.textContent = t.title;
    span.className = 'todo-title' + (t.done ? ' done' : '');
    span.onclick = async () => {
      await fetch(`${api}/${t.id}`, {
        method: 'PUT',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ done: !t.done })
      });
      fetchTodos();
    };

    const del = document.createElement('button');
    del.textContent = 'Delete';
    del.onclick = async (e) => {
      e.stopPropagation();
      await fetch(`${api}/${t.id}`, { method: 'DELETE' });
      fetchTodos();
    };

    li.appendChild(span);
    li.appendChild(del);
    list.appendChild(li);
  });
}

document.getElementById('todo-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const input = document.getElementById('todo-input');
  const title = input.value.trim();
  if (!title) return;
  await fetch(api, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title })
  });
  input.value = '';
  fetchTodos();
});

// initial load
fetchTodos();
