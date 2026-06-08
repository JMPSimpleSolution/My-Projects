import React, { useEffect, useState, useCallback } from 'react';
import { createRoot } from 'react-dom/client';
import {
  LayoutDashboard, Server, CheckSquare, Shield, ScrollText,
  LogOut, AlertTriangle, Plus, Trash2, RefreshCw, Clock
} from 'lucide-react';
import './styles.css';

const API = import.meta.env.VITE_API_URL || '/api';

function api(path, options = {}) {
  const token = localStorage.getItem('hms_token');
  return fetch(`${API}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  }).then(async (res) => {
    if (!res.ok) throw new Error((await res.json()).detail || 'Request failed');
    return res.json();
  });
}

/* ── Helpers ── */
function prioClass(p)   { return p === 'high' ? 'prio-high' : p === 'low' ? 'prio-low' : 'prio-medium'; }
function statusBadge(s) {
  const m = { active:'badge-green', inactive:'badge-gray', open:'badge-amber', done:'badge-green', closed:'badge-gray' };
  return <span className={`badge ${m[s] || 'badge-blue'}`}>{s}</span>;
}
function initials(email) { return (email || '?').slice(0, 2).toUpperCase(); }
function relTime(iso) {
  const d = Math.floor((Date.now() - new Date(iso)) / 1000);
  if (d < 60)    return `${d}s ago`;
  if (d < 3600)  return `${Math.floor(d/60)}m ago`;
  if (d < 86400) return `${Math.floor(d/3600)}h ago`;
  return `${Math.floor(d/86400)}d ago`;
}

/* ── Login ── */
function Login({ onLogin }) {
  const [email, setEmail]       = useState('admin@example.com');
  const [password, setPassword] = useState('ChangeMe123!');
  const [error, setError]       = useState('');
  const [loading, setLoading]   = useState(false);

  async function submit(e) {
    e.preventDefault(); setError(''); setLoading(true);
    try {
      const data = await api('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
      localStorage.setItem('hms_token', data.access_token);
      onLogin();
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  }

  return (
    <div className="login-bg">
      <div className="login-card">
        <div className="oem-strip" />
        <div className="login-brand">
          <div className="login-logo">H</div>
          <h1>Hermes</h1>
          <p>OEM Operations Platform</p>
        </div>
        <form onSubmit={submit} style={{ display:'flex', flexDirection:'column', gap:14 }}>
          <div className="login-field">
            <label>Email address</label>
            <input className="input-field" value={email} onChange={e => setEmail(e.target.value)} />
          </div>
          <div className="login-field">
            <label>Password</label>
            <input className="input-field" type="password" value={password} onChange={e => setPassword(e.target.value)} />
          </div>
          {error && <div className="login-error">{error}</div>}
          <button type="submit" className="btn btn-primary login-submit" disabled={loading}>
            {loading ? 'Signing in…' : 'Sign in to Hermes'}
          </button>
        </form>
      </div>
    </div>
  );
}

/* ── Stat Card ── */
function StatCard({ icon, iconColor, label, value, delta, deltaType }) {
  return (
    <div className="stat-card">
      <div className="stat-card-top">
        <div className={`stat-icon ${iconColor}`}>{icon}</div>
        {delta !== undefined && <span className={`stat-delta ${deltaType}`}>{delta}</span>}
      </div>
      <div className="stat-value">{value ?? '—'}</div>
      <div className="stat-label">{label}</div>
    </div>
  );
}

/* ── Dashboard ── */
function DashboardView({ stats, assets, tasks, audit }) {
  const recent   = audit.slice(0, 6);
  const openTasks = tasks.filter(t => t.status === 'open').slice(0, 6);

  return (
    <>
      <div className="stat-row">
        <StatCard icon={<Server size={18}/>}       iconColor="blue"  label="Total Assets"   value={stats?.asset_count}             delta="Fleet"  deltaType="up" />
        <StatCard icon={<Shield size={18}/>}        iconColor="green" label="Active Assets"  value={stats?.active_asset_count}       delta="Online" deltaType="up" />
        <StatCard icon={<CheckSquare size={18}/>}   iconColor="amber" label="Open Tasks"     value={stats?.open_task_count}          delta={stats?.open_task_count > 0 ? 'Pending' : 'Clear'} deltaType={stats?.open_task_count > 0 ? 'warn' : 'up'} />
        <StatCard icon={<AlertTriangle size={18}/>} iconColor="red"   label="High Priority"  value={stats?.high_priority_task_count} delta={stats?.high_priority_task_count > 0 ? 'Urgent' : 'Clear'} deltaType={stats?.high_priority_task_count > 0 ? 'down' : 'up'} />
      </div>

      <div className="grid-two">
        <div className="card">
          <div className="card-header">
            <span className="card-title">Open Tasks</span>
            <span className="badge badge-amber">{stats?.open_task_count} open</span>
          </div>
          {openTasks.length === 0
            ? <p className="empty">No open tasks — all clear.</p>
            : <table className="data-table">
                <thead><tr><th>Task</th><th>Priority</th><th>Asset</th><th>Age</th></tr></thead>
                <tbody>
                  {openTasks.map(t => (
                    <tr key={t.id}>
                      <td style={{fontWeight:500}}>{t.title}</td>
                      <td><span className={`prio-dot ${prioClass(t.priority)}`}/>{t.priority}</td>
                      <td className="td-muted">{t.asset_id ? `#${t.asset_id}` : '—'}</td>
                      <td className="td-muted">{relTime(t.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
          }
        </div>

        <div className="card">
          <div className="card-header">
            <span className="card-title">Recent Activity</span>
            <span className="badge badge-blue">Live</span>
          </div>
          {recent.length === 0
            ? <p className="empty">No audit events yet.</p>
            : <table className="data-table">
                <tbody>
                  {recent.map(row => (
                    <tr key={row.id}>
                      <td>
                        <div className="user-avatar" style={{width:22,height:22,fontSize:9,borderRadius:5,display:'inline-flex',alignItems:'center',justifyContent:'center',flexShrink:0}}>
                          {initials(row.actor_email)}
                        </div>
                      </td>
                      <td><span className="audit-action">{row.action}</span></td>
                      <td className="td-muted">{row.entity_type}</td>
                      <td className="td-muted" style={{whiteSpace:'nowrap',fontSize:11}}>{relTime(row.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
          }
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <span className="card-title">Asset Fleet Overview</span>
          <span style={{fontSize:12,color:'var(--text-muted)'}}>Showing {Math.min(assets.length,8)} of {assets.length}</span>
        </div>
        {assets.length === 0
          ? <p className="empty">No assets registered yet.</p>
          : <table className="data-table">
              <thead><tr><th>Name</th><th>Category</th><th>Hostname</th><th>IP Address</th><th>Location</th><th>Status</th></tr></thead>
              <tbody>
                {assets.slice(0, 8).map(a => (
                  <tr key={a.id}>
                    <td style={{fontWeight:600}}>{a.name}</td>
                    <td className="td-muted">{a.category}</td>
                    <td className="td-muted">{a.hostname || '—'}</td>
                    <td className="td-muted">{a.ip_address || '—'}</td>
                    <td className="td-muted">{a.location || '—'}</td>
                    <td>{statusBadge(a.status)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
        }
      </div>
    </>
  );
}

/* ── Assets ── */
function AssetsView({ assets, onRefresh }) {
  const [name, setName]         = useState('');
  const [category, setCategory] = useState('general');
  const [hostname, setHostname] = useState('');
  const [ip, setIp]             = useState('');
  const [location, setLocation] = useState('');
  const [busy, setBusy]         = useState(false);

  async function add(e) {
    e.preventDefault(); setBusy(true);
    try {
      await api('/assets', { method: 'POST', body: JSON.stringify({ name, category, hostname:hostname||null, ip_address:ip||null, location:location||null }) });
      setName(''); setHostname(''); setIp(''); setLocation('');
      onRefresh();
    } finally { setBusy(false); }
  }

  async function remove(id) {
    if (!confirm('Delete this asset?')) return;
    await api(`/assets/${id}`, { method: 'DELETE' });
    onRefresh();
  }

  async function toggleStatus(a) {
    await api(`/assets/${a.id}`, { method: 'PATCH', body: JSON.stringify({ status: a.status === 'active' ? 'inactive' : 'active' }) });
    onRefresh();
  }

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Asset Registry</span>
        <span className="badge badge-blue">{assets.length} total</span>
      </div>
      <form onSubmit={add} style={{display:'flex',flexWrap:'wrap',gap:8,marginBottom:18}}>
        <input className="input-field" style={{flex:'1 1 140px'}} placeholder="Name *" value={name} onChange={e=>setName(e.target.value)} required />
        <input className="input-field" style={{flex:'1 1 110px'}} placeholder="Category" value={category} onChange={e=>setCategory(e.target.value)} />
        <input className="input-field" style={{flex:'1 1 130px'}} placeholder="Hostname" value={hostname} onChange={e=>setHostname(e.target.value)} />
        <input className="input-field" style={{flex:'1 1 110px'}} placeholder="IP Address" value={ip} onChange={e=>setIp(e.target.value)} />
        <input className="input-field" style={{flex:'1 1 110px'}} placeholder="Location" value={location} onChange={e=>setLocation(e.target.value)} />
        <button type="submit" className="btn btn-primary btn-sm" disabled={busy || !name}><Plus size={14}/> Add</button>
      </form>
      {assets.length === 0
        ? <p className="empty">No assets registered.</p>
        : <table className="data-table">
            <thead><tr><th>Name</th><th>Category</th><th>Hostname</th><th>IP</th><th>Location</th><th>Status</th><th></th></tr></thead>
            <tbody>
              {assets.map(a => (
                <tr key={a.id}>
                  <td style={{fontWeight:600}}>{a.name}</td>
                  <td className="td-muted">{a.category}</td>
                  <td className="td-muted">{a.hostname || '—'}</td>
                  <td className="td-muted">{a.ip_address || '—'}</td>
                  <td className="td-muted">{a.location || '—'}</td>
                  <td>
                    <button className="btn btn-ghost btn-sm" onClick={()=>toggleStatus(a)} style={{padding:'3px 9px',fontSize:11,border:'none'}}>
                      {statusBadge(a.status)}
                    </button>
                  </td>
                  <td>
                    <button className="btn btn-danger btn-sm" onClick={()=>remove(a.id)} style={{padding:'4px 8px'}}>
                      <Trash2 size={13}/>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
      }
    </div>
  );
}

/* ── Tasks ── */
function TasksView({ tasks, assets, onRefresh }) {
  const [title, setTitle]       = useState('');
  const [priority, setPriority] = useState('medium');
  const [assetId, setAssetId]   = useState('');
  const [busy, setBusy]         = useState(false);

  async function add(e) {
    e.preventDefault(); setBusy(true);
    try {
      await api('/tasks', { method: 'POST', body: JSON.stringify({ title, priority, asset_id: assetId ? Number(assetId) : null }) });
      setTitle(''); setPriority('medium'); setAssetId('');
      onRefresh();
    } finally { setBusy(false); }
  }

  async function toggle(t) {
    await api(`/tasks/${t.id}`, { method: 'PATCH', body: JSON.stringify({ status: t.status === 'open' ? 'done' : 'open' }) });
    onRefresh();
  }

  async function remove(id) {
    if (!confirm('Delete this task?')) return;
    await api(`/tasks/${id}`, { method: 'DELETE' });
    onRefresh();
  }

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Task Queue</span>
        <span className="badge badge-amber">{tasks.filter(t=>t.status==='open').length} open</span>
      </div>
      <form onSubmit={add} style={{display:'flex',flexWrap:'wrap',gap:8,marginBottom:18}}>
        <input className="input-field" style={{flex:'2 1 200px'}} placeholder="Task title *" value={title} onChange={e=>setTitle(e.target.value)} required />
        <select className="input-field" style={{flex:'0 0 115px'}} value={priority} onChange={e=>setPriority(e.target.value)}>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
        <select className="input-field" style={{flex:'1 1 150px'}} value={assetId} onChange={e=>setAssetId(e.target.value)}>
          <option value="">No asset</option>
          {assets.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
        </select>
        <button type="submit" className="btn btn-primary btn-sm" disabled={busy||!title}><Plus size={14}/> Add</button>
      </form>
      {tasks.length === 0
        ? <p className="empty">No tasks yet.</p>
        : <table className="data-table">
            <thead><tr><th>Title</th><th>Priority</th><th>Asset</th><th>Status</th><th>Updated</th><th></th></tr></thead>
            <tbody>
              {tasks.map(t => (
                <tr key={t.id} style={t.status==='done'?{opacity:.5}:{}}>
                  <td style={{fontWeight:500}}>{t.title}</td>
                  <td><span className={`prio-dot ${prioClass(t.priority)}`}/>{t.priority}</td>
                  <td className="td-muted">{t.asset_id ? (assets.find(a=>a.id===t.asset_id)?.name ?? `#${t.asset_id}`) : '—'}</td>
                  <td>
                    <button className="btn btn-ghost btn-sm" onClick={()=>toggle(t)} style={{padding:'3px 9px',fontSize:11,border:'none'}}>
                      {statusBadge(t.status)}
                    </button>
                  </td>
                  <td className="td-muted">{relTime(t.updated_at)}</td>
                  <td>
                    <button className="btn btn-danger btn-sm" onClick={()=>remove(t.id)} style={{padding:'4px 8px'}}>
                      <Trash2 size={13}/>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
      }
    </div>
  );
}

/* ── Audit ── */
function AuditView({ audit }) {
  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Audit Log</span>
        <span className="badge badge-gray">{audit.length} events</span>
      </div>
      {audit.length === 0
        ? <p className="empty">No audit events yet.</p>
        : <table className="data-table">
            <thead><tr><th>Time</th><th>Actor</th><th>Action</th><th>Entity</th><th>Detail</th></tr></thead>
            <tbody>
              {audit.map(row => (
                <tr key={row.id}>
                  <td className="td-muted" style={{whiteSpace:'nowrap',fontSize:12}}>
                    <Clock size={11} style={{verticalAlign:'middle',marginRight:4,opacity:.4}}/>
                    {new Date(row.created_at).toLocaleString()}
                  </td>
                  <td>
                    <div style={{display:'flex',alignItems:'center',gap:7}}>
                      <div className="user-avatar" style={{width:22,height:22,fontSize:9,borderRadius:5,display:'inline-flex',alignItems:'center',justifyContent:'center',flexShrink:0}}>
                        {initials(row.actor_email)}
                      </div>
                      <span style={{fontSize:12}}>{row.actor_email}</span>
                    </div>
                  </td>
                  <td><span className="audit-action">{row.action}</span></td>
                  <td className="td-muted">{row.entity_type}{row.entity_id ? ` #${row.entity_id}` : ''}</td>
                  <td className="td-muted" style={{fontSize:12,maxWidth:220,overflow:'hidden',textOverflow:'ellipsis',whiteSpace:'nowrap'}}>{row.detail || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
      }
    </div>
  );
}

/* ── Shell ── */
const PAGE_META = {
  dashboard: { label: 'Dashboard',  icon: <LayoutDashboard size={16}/> },
  assets:    { label: 'Assets',     icon: <Server size={16}/> },
  tasks:     { label: 'Tasks',      icon: <CheckSquare size={16}/> },
  audit:     { label: 'Audit Log',  icon: <ScrollText size={16}/> },
};

function Shell({ user, onLogout }) {
  const [page, setPage]     = useState('dashboard');
  const [stats, setStats]   = useState(null);
  const [assets, setAssets] = useState([]);
  const [tasks, setTasks]   = useState([]);
  const [audit, setAudit]   = useState([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    try {
      const [d, a, t, l] = await Promise.all([
        api('/dashboard'), api('/assets'), api('/tasks'), api('/audit'),
      ]);
      setStats(d); setAssets(a); setTasks(t); setAudit(l);
    } catch { onLogout(); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { load(); }, []);

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <div className="logo-mark">H</div>
          <div className="logo-text">
            <h2>Hermes</h2>
            <span>OEM Platform</span>
          </div>
        </div>

        <nav className="sidebar-nav">
          <div className="nav-group-label">Main</div>
          {Object.keys(PAGE_META).map(p => (
            <button key={p} className={`nav-item${page === p ? ' active' : ''}`} onClick={() => setPage(p)}>
              {PAGE_META[p].icon}
              {PAGE_META[p].label}
              {p === 'tasks' && stats?.open_task_count > 0 &&
                <span style={{marginLeft:'auto',background:'var(--amber)',color:'#000',borderRadius:99,fontSize:10,padding:'1px 6px',fontWeight:700}}>
                  {stats.open_task_count}
                </span>
              }
            </button>
          ))}
          <div className="nav-group-label" style={{marginTop:8}}>System</div>
          <button className="nav-item" onClick={load}>
            <RefreshCw size={16}/> Refresh
          </button>
        </nav>

        <div className="sidebar-footer">
          <div className="user-chip">
            <div className="user-avatar">{initials(user?.email)}</div>
            <div className="user-info">
              <div className="name">{user?.email}</div>
              <div className="role">{user?.is_admin ? 'Administrator' : 'Operator'}</div>
            </div>
            <button className="logout-btn" onClick={onLogout} title="Sign out"><LogOut size={14}/></button>
          </div>
        </div>
      </aside>

      <div className="main">
        <div className="topbar">
          <span className="topbar-title">{PAGE_META[page]?.label}</span>
          <div className="status-dot"/>
          <span className="topbar-badge">Hermes OEM</span>
        </div>
        <div className="page-content">
          {loading
            ? <p className="empty" style={{paddingTop:60}}>Loading Hermes…</p>
            : page === 'dashboard' ? <DashboardView stats={stats} assets={assets} tasks={tasks} audit={audit}/>
            : page === 'assets'    ? <AssetsView assets={assets} onRefresh={load}/>
            : page === 'tasks'     ? <TasksView tasks={tasks} assets={assets} onRefresh={load}/>
            : page === 'audit'     ? <AuditView audit={audit}/>
            : null
          }
        </div>
      </div>
    </div>
  );
}

/* ── Root ── */
function Root() {
  const [authed, setAuthed] = useState(Boolean(localStorage.getItem('hms_token')));
  const [user, setUser]     = useState(null);

  useEffect(() => {
    if (authed && !user) {
      api('/me').then(setUser).catch(() => { localStorage.removeItem('hms_token'); setAuthed(false); });
    }
  }, [authed]);

  function logout() { localStorage.removeItem('hms_token'); setAuthed(false); setUser(null); }

  if (!authed) return <Login onLogin={() => setAuthed(true)} />;
  return <Shell user={user} onLogout={logout} />;
}

createRoot(document.getElementById('root')).render(<Root />);
