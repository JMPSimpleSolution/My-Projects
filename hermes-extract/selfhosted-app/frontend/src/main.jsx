import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Server, CheckSquare, Shield, LogOut } from 'lucide-react';
import './styles.css';

const API = import.meta.env.VITE_API_URL || '/api';

function request(path, options = {}) {
  const token = localStorage.getItem('token');
  return fetch(`${API}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {})
    }
  }).then(async (res) => {
    if (!res.ok) throw new Error((await res.json()).detail || 'Request failed');
    return res.json();
  });
}

function Login({ onLogin }) {
  const [email, setEmail] = useState('admin@example.com');
  const [password, setPassword] = useState('ChangeMe123!');
  const [error, setError] = useState('');

  async function submit(e) {
    e.preventDefault();
    setError('');
    try {
      const data = await request('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
      localStorage.setItem('token', data.access_token);
      onLogin();
    } catch (err) {
      setError(err.message);
    }
  }

  return <main className="login">
    <form onSubmit={submit} className="card login-card">
      <h1>Control App</h1>
      <p>Self-hosted operations dashboard.</p>
      <label>Email<input value={email} onChange={e => setEmail(e.target.value)} /></label>
      <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} /></label>
      {error && <div className="error">{error}</div>}
      <button>Sign in</button>
    </form>
  </main>;
}

function Metric({ icon, label, value }) {
  return <div className="metric card"><div>{icon}</div><span>{label}</span><strong>{value}</strong></div>;
}

function App() {
  const [authed, setAuthed] = useState(Boolean(localStorage.getItem('token')));
  const [dashboard, setDashboard] = useState(null);
  const [assets, setAssets] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [audit, setAudit] = useState([]);
  const [assetName, setAssetName] = useState('');
  const [taskTitle, setTaskTitle] = useState('');

  async function load() {
    const [d, a, t, l] = await Promise.all([
      request('/dashboard'), request('/assets'), request('/tasks'), request('/audit')
    ]);
    setDashboard(d); setAssets(a); setTasks(t); setAudit(l);
  }

  useEffect(() => { if (authed) load().catch(() => setAuthed(false)); }, [authed]);

  if (!authed) return <Login onLogin={() => setAuthed(true)} />;

  async function addAsset(e) {
    e.preventDefault();
    await request('/assets', { method: 'POST', body: JSON.stringify({ name: assetName }) });
    setAssetName(''); load();
  }

  async function addTask(e) {
    e.preventDefault();
    await request('/tasks', { method: 'POST', body: JSON.stringify({ title: taskTitle }) });
    setTaskTitle(''); load();
  }

  async function patchTask(id, status) {
    await request(`/tasks/${id}`, { method: 'PATCH', body: JSON.stringify({ status }) });
    load();
  }

  function logout() { localStorage.removeItem('token'); setAuthed(false); }

  return <main className="app">
    <header>
      <div><h1>Control App</h1><p>Native self-hosted web application.</p></div>
      <button className="secondary" onClick={logout}><LogOut size={16}/> Logout</button>
    </header>

    {dashboard && <section className="grid metrics">
      <Metric icon={<Server/>} label="Assets" value={dashboard.asset_count}/>
      <Metric icon={<Shield/>} label="Active Assets" value={dashboard.active_asset_count}/>
      <Metric icon={<CheckSquare/>} label="Open Tasks" value={dashboard.open_task_count}/>
      <Metric icon={<CheckSquare/>} label="High Priority" value={dashboard.high_priority_task_count}/>
    </section>}

    <section className="grid two">
      <div className="card">
        <h2>Assets</h2>
        <form onSubmit={addAsset} className="inline"><input placeholder="New asset name" value={assetName} onChange={e=>setAssetName(e.target.value)} required/><button>Add</button></form>
        <table><tbody>{assets.map(a => <tr key={a.id}><td>{a.name}</td><td>{a.category}</td><td>{a.status}</td></tr>)}</tbody></table>
      </div>
      <div className="card">
        <h2>Tasks</h2>
        <form onSubmit={addTask} className="inline"><input placeholder="New task" value={taskTitle} onChange={e=>setTaskTitle(e.target.value)} required/><button>Add</button></form>
        <table><tbody>{tasks.map(t => <tr key={t.id}><td>{t.title}</td><td>{t.priority}</td><td><button className="tiny" onClick={()=>patchTask(t.id, t.status === 'open' ? 'done' : 'open')}>{t.status}</button></td></tr>)}</tbody></table>
      </div>
    </section>

    <section className="card">
      <h2>Audit Log</h2>
      <table><tbody>{audit.map(row => <tr key={row.id}><td>{new Date(row.created_at).toLocaleString()}</td><td>{row.actor_email}</td><td>{row.action}</td><td>{row.entity_type}</td><td>{row.detail}</td></tr>)}</tbody></table>
    </section>
  </main>;
}

createRoot(document.getElementById('root')).render(<App />);
