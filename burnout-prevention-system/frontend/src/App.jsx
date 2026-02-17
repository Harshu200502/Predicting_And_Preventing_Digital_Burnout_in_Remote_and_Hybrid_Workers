import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts';
import './App.css';

/**
 * PROACTIVE BURNOUT PREVENTION SYSTEM (B.P.S) v5.0
 * 
 * CORE ARCHITECTURE:
 * - Session-Based Authentication (Gatekeeper)
 * - Hierarchical Temporal Routing (Home Hub)
 * - Logic-Guarded Analysis Engine
 */

const BACKEND_URL = 'http://localhost:5000';
const headers = { 'Content-Type': 'application/json' };

function App() {
    // AUTHENTICATION STATE
    const [user, setUser] = useState(null); // {username, name}
    const [authMode, setAuthMode] = useState('login'); // login | signup
    const [authForm, setAuthForm] = useState({ username: '', password: '', name: '' });
    const [authError, setAuthError] = useState(null);

    // HIERARCHICAL ROUTER
    const [view, setView] = useState('home');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // DASHBOARD DATA STATES
    const [dailyTasks, setDailyTasks] = useState([
        { id: 1, start: '09:00', end: '11:00', title: 'High-Intensity Project Focus' },
        { id: 2, start: '11:15', end: '13:00', title: 'Client Strategic Alignment' },
        { id: 3, start: '14:00', end: '15:30', title: 'Deep Workflow Execution' }
    ]);

    const [weeklyTasks, setWeeklyTasks] = useState([
        { day: 'Monday', tasks: [{ id: 1, start: '09:00', end: '17:00', title: 'Core Dev' }] },
        { day: 'Tuesday', tasks: [{ id: 2, start: '09:00', end: '17:00', title: 'Client Meetings' }] },
        { day: 'Wednesday', tasks: [{ id: 3, start: '09:00', end: '17:00', title: 'Deep Work' }] },
        { day: 'Thursday', tasks: [{ id: 4, start: '09:00', end: '17:00', title: 'Sprint Review' }] },
        { day: 'Friday', tasks: [{ id: 5, start: '09:00', end: '17:00', title: 'Release Support' }] },
        { day: 'Saturday', tasks: [] },
        { day: 'Sunday', tasks: [] }
    ]);

    const [jdr, setJdr] = useState({ workload: 8, social_support: 50, wlb: 50 });
    const [results, setResults] = useState(null);
    const [statusIdx, setStatusIdx] = useState(0);
    const [meterWidth, setMeterWidth] = useState(0);

    const loadingStatuses = [
        "Calibrating Temporal Density...",
        "Executing Deterministic Logic...",
        "Scaling Iterative Components...",
        "Finalizing Optimization Map..."
    ];

    const config = {
        workload: { min: 4, max: 14, step: 0.5, label: "Work Hours" },
        social_support: { min: 0, max: 100, step: 1, label: "Support Level" },
        wlb: { min: 0, max: 100, step: 1, label: "Life Balance" }
    };

    // --- AUTHENTICATION LOGIC ---
    const handleAuthInput = (e) => setAuthForm({ ...authForm, [e.target.name]: e.target.value });

    const handleLogin = async (e) => {
        e.preventDefault();
        setAuthError(null);
        try {
            const res = await axios.post(`${BACKEND_URL}/api/login`, {
                username: authForm.username,
                password: authForm.password
            });
            setUser(res.data.user);
            setView('home');
        } catch (err) {
            setAuthError(err.response?.data?.error || "Credentials invalid.");
        }
    };

    const handleSignup = async (e) => {
        e.preventDefault();
        setAuthError(null);
        try {
            const res = await axios.post(`${BACKEND_URL}/api/signup`, authForm);
            setUser(res.data.user);
            setView('home');
        } catch (err) {
            setAuthError(err.response?.data?.error || "Provisioning failed.");
        }
    };

    const handleLogout = () => {
        setUser(null);
        setView('home');
        setAuthForm({ username: '', password: '', name: '' });
    };

    // --- CORE ENGINE SYNC ---
    useEffect(() => {
        if (loading) {
            const i = setInterval(() => setStatusIdx(p => (p + 1) % loadingStatuses.length), 380);
            return () => clearInterval(i);
        }
    }, [loading]);

    useEffect(() => {
        if (results && view === 'results') {
            const t = setTimeout(() => setMeterWidth(results.burnout_risk.score), 200);
            return () => clearTimeout(t);
        } else setMeterWidth(0);
    }, [results, view]);

    // --- DASHBOARD ACTIONS ---
    const handleJdrChange = (k, v) => setJdr(p => ({ ...p, [k]: parseFloat(v) }));
    const handleDailyTaskChange = (id, f, v) => setDailyTasks(p => p.map(t => t.id === id ? { ...t, [f]: v } : t));
    const addDailyTask = () => setDailyTasks([...dailyTasks, { id: Date.now(), start: '16:00', end: '17:00', title: '' }]);
    const removeDailyTask = (id) => setDailyTasks(dailyTasks.filter(t => t.id !== id));

    const handleWeeklyTaskChange = (dayIdx, taskId, f, v) => {
        setWeeklyTasks(p => p.map((d, i) => i === dayIdx ? {
            ...d, tasks: d.tasks.map(t => t.id === taskId ? { ...t, [f]: v } : t)
        } : d));
    };
    const addWeeklyTask = (dayIdx) => {
        setWeeklyTasks(p => p.map((d, i) => i === dayIdx ? {
            ...d, tasks: [...d.tasks, { id: Date.now(), start: '09:00', end: '10:00', title: '' }]
        } : d));
    };

    const handleRunEngine = async (mode = 'daily') => {
        setLoading(true);
        setError(null);
        try {
            const schedule = mode === 'daily' ? dailyTasks : weeklyTasks.flatMap(d => d.tasks);
            const valid = schedule.filter(t => t.title.trim() && t.start && t.end);
            if (valid.length === 0) throw new Error("Operational protocol requires at least one objective.");
            const response = await axios.post(`${BACKEND_URL}/api/analyze`, {
                schedule: valid,
                workload: jdr.workload,
                social_support: jdr.social_support,
                wlb: jdr.wlb
            }, { headers });
            setTimeout(() => {
                setResults(response.data);
                setLoading(false);
                setView('results');
            }, 1000);
        } catch (err) {
            setError(err.response?.data?.error || err.message || "Engine Linkage Failed.");
            setLoading(false);
        }
    };

    const getRiskColor = (level) => {
        if (level === 'High') return '#facc15';
        if (level === 'Moderate') return '#eab308';
        return '#60a5fa';
    };

    // --- RENDER GATEKEEPER ---
    if (!user) {
        return (
            <div className="system-shell">
                <div className="slate-depth-backdrop"></div>
                <div className="auth-gatekeeper-view">
                    <header className="auth-header">
                        <div className="meta-bracket">
                            <span className="id-node">B.P.S GATEKEEPER v5.0</span>
                            <span className="live-status">SECURITY ACTIVE</span>
                        </div>
                        <h1 className="hero-tagline-massive">Identity Validation</h1>
                    </header>

                    <div className="auth-card">
                        <div className="auth-tabs">
                            <button className={authMode === 'login' ? 'active' : ''} onClick={() => setAuthMode('login')}>LOGIN</button>
                            <button className={authMode === 'signup' ? 'active' : ''} onClick={() => setAuthMode('signup')}>SIGNUP</button>
                        </div>

                        <form className="auth-form" onSubmit={authMode === 'login' ? handleLogin : handleSignup}>
                            {authMode === 'signup' && (
                                <input type="text" name="name" placeholder="Full Name" value={authForm.name} onChange={handleAuthInput} required />
                            )}
                            <input type="text" name="username" placeholder="Username" value={authForm.username} onChange={handleAuthInput} required />
                            <input type="password" name="password" placeholder="Key Protocol (Password)" value={authForm.password} onChange={handleAuthInput} required />

                            {authError && <p className="auth-err">{authError}</p>}

                            <button type="submit" className="base-btn primary-btn-vibrant">
                                {authMode === 'login' ? 'Establish Linkage' : 'Provision Account'}
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="system-shell">
            <div className="slate-depth-backdrop"></div>

            {loading && (
                <div className="ai-processing-overlay">
                    <div className="scanner-line"></div>
                    <p className="scanner-tag">AI ANALYSIS ENGINE ACTIVE</p>
                    <p className="scanner-step">{loadingStatuses[statusIdx]}</p>
                </div>
            )}

            <header className="lane-header">
                <div className="meta-bracket">
                    <span className="id-node">B.P.S CORE v5.0</span>
                    <span className="user-node">IDENTITY: {user.name}</span>
                </div>
                <div className="nav-actions">
                    {view !== 'home' && (
                        <button className="hub-return-btn" onClick={() => setView('home')}>← Return to Hub</button>
                    )}
                    <button className="logout-btn" onClick={handleLogout}>Terminate Session (Logout)</button>
                </div>
            </header>

            <main className="interaction-lane">
                {/* HOME HUB */}
                {view === 'home' && (
                    <div className="home-hub-view">
                        <section className="hub-hero">
                            <h1 className="hero-tagline-massive">Hey {user.name.split(' ')[0]}, what tasks wait for you today?</h1>
                            <p className="hub-subtext">Session Active. Choose your temporal optimization strategy.</p>
                        </section>
                        <div className="hub-blocks-grid">
                            <div className="hub-block" onClick={() => setView('daily')}>
                                <div className="block-icon">⏳</div>
                                <h2>Optimize Your Day</h2>
                                <p>Fine-tune today's workflow with micro-level analysis.</p>
                                <span className="block-action">Launch Daily Mode →</span>
                            </div>
                            <div className="hub-block" onClick={() => setView('weekly')}>
                                <div className="block-icon">📅</div>
                                <h2>Strategize Your Week</h2>
                                <p>Map macro-level trends across the 7-day scale.</p>
                                <span className="block-action">Launch Weekly Mode →</span>
                            </div>
                        </div>
                    </div>
                )}

                {/* DAILY VIEW (RETAINED) */}
                {view === 'daily' && (
                    <div className="input-vertical-stack">
                        <h1 className="hero-tagline-massive">Daily Optimization Hub</h1>
                        <section className="context-metrics-card">
                            <div className="card-top"><h3>Diagnostic Context</h3><p>JD-R Mapping</p></div>
                            <div className="slider-grid">
                                {Object.keys(jdr).map(key => (
                                    <div key={key} className="control-unit">
                                        <div className="unit-info"><span>{config[key].label}</span><span className="unit-val">{jdr[key]}</span></div>
                                        <input className="human-range" type="range" min={config[key].min} max={config[key].max} step={config[key].step} value={jdr[key]} onChange={(e) => handleJdrChange(key, e.target.value)} />
                                    </div>
                                ))}
                            </div>
                        </section>
                        <section className="protocol-container">
                            <div className="protocol-header"><h2>Daily Routine Protocol</h2><span className="data-type">MICRO LOGGING</span></div>
                            <div className="task-scroll-viewport">
                                {dailyTasks.map(t => (
                                    <div key={t.id} className="task-row">
                                        <div className="time-group">
                                            <input type="time" value={t.start} onChange={e => handleDailyTaskChange(t.id, 'start', e.target.value)} />
                                            <span>≫</span>
                                            <input type="time" value={t.end} onChange={e => handleDailyTaskChange(t.id, 'end', e.target.value)} />
                                        </div>
                                        <input className="task-title-field" type="text" placeholder="Objective..." value={t.title} onChange={e => handleDailyTaskChange(t.id, 'title', e.target.value)} />
                                        <button className="del-btn" onClick={() => removeDailyTask(t.id)}>×</button>
                                    </div>
                                ))}
                            </div>
                            <footer className="hub-actions">
                                <div className="btn-group">
                                    <button className="base-btn ghost-btn" onClick={addDailyTask}>+ Append Row</button>
                                    <button className="base-btn primary-btn-vibrant" onClick={() => handleRunEngine('daily')}>Execute Analysis Engine</button>
                                </div>
                            </footer>
                        </section>
                    </div>
                )}

                {/* WEEKLY VIEW (RETAINED) */}
                {view === 'weekly' && (
                    <div className="weekly-strategy-view">
                        <h1 className="hero-tagline-massive">Weekly Strategy</h1>
                        <section className="weekly-grid-container">
                            <div className="weekly-grid">
                                {weeklyTasks.map((day, dIdx) => (
                                    <div key={day.day} className="day-column">
                                        <h3>{day.day}</h3>
                                        <div className="day-tasks">
                                            {day.tasks.map(t => (
                                                <div key={t.id} className="weekly-task-pill">
                                                    <input type="text" value={t.title} placeholder="Task" onChange={e => handleWeeklyTaskChange(dIdx, t.id, 'title', e.target.value)} />
                                                    <div className="pill-times">
                                                        <input type="time" value={t.start} onChange={e => handleWeeklyTaskChange(dIdx, t.id, 'start', e.target.value)} /><input type="time" value={t.end} onChange={e => handleWeeklyTaskChange(dIdx, t.id, 'end', e.target.value)} />
                                                    </div>
                                                </div>
                                            ))}
                                            <button className="add-pill-btn" onClick={() => addWeeklyTask(dIdx)}>+ Add</button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </section>
                        <footer className="weekly-footer">
                            <button className="base-btn primary-btn-vibrant" onClick={() => handleRunEngine('weekly')}>Run Weekly Analysis</button>
                        </footer>
                    </div>
                )}

                {/* RESULTS VIEW (RETAINED) */}
                {view === 'results' && results && (
                    <div className="results-architecture">
                        <div className="trend-pod-card">
                            <h3>Temporal Burnout Forecast</h3>
                            <div className="chart-viewport">
                                <ResponsiveContainer width="100%" height={260}><AreaChart data={results.burnout_risk.trend}><defs><linearGradient id="colorRisk" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#facc15" stopOpacity={0.4} /><stop offset="95%" stopColor="#facc15" stopOpacity={0} /></linearGradient></defs><CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} /><XAxis dataKey="time" stroke="#94a3b8" fontSize={11} tickLine={false} axisLine={false} /><Area type="monotone" dataKey="risk" stroke="#facc15" strokeWidth={3} fillOpacity={1} fill="url(#colorRisk)" /></AreaChart></ResponsiveContainer>
                            </div>
                        </div>
                        <div className="results-grid">
                            <div className="risk-summary-stack">
                                <div className="pod stat-pod">
                                    <h3>Estimated Risk: <span style={{ color: getRiskColor(results.burnout_risk.level) }}>{results.burnout_risk.level} ({results.burnout_risk.score}%)</span></h3>
                                    <div className="meter-rail"><div className="meter-glow" style={{ width: `${meterWidth}%`, background: getRiskColor(results.burnout_risk.level) }}></div></div>
                                </div>
                                <div className="pod insight-pod" style={{ borderColor: getRiskColor(results.burnout_risk.level) }}>
                                    <h4>AI Optimization Narrative</h4><p>{results.burnout_risk.reason}</p>
                                </div>
                            </div>
                            <div className="pod log-pod">
                                <h3>Optimized Schedule Log</h3>
                                <div className="log-scroll-area">
                                    {results.modified.map((item, i) => (
                                        <div key={i} className={`log-row ${item.type === 'prevention' ? 'prevention-active' : ''}`}>
                                            <span className="item-time">{item.start} - {item.end}</span>
                                            <div className="item-details"><span className="item-title">{item.title}</span>{item.type === 'prevention' && <span className="ai-badge">AI EXERCISE</span>}</div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}

export default App;


