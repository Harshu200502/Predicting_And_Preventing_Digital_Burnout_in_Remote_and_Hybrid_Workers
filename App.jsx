import React, { useState, useEffect, useMemo } from 'react';
import axios from 'axios';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, ResponsiveContainer, BarChart, Bar, Cell, Tooltip } from 'recharts';
import './App.css';

/**
 * PROTOCOL 10.0: SMART RECOVERY ENGINE
 * 
 * CORE ARCHITECTURE:
 * - AI Buffer Injection & Smart Suggest Loop
 * - Dynamic Overload Zone Highlighting
 * - Trend Graph Synchronization
 */

const BACKEND_URL = 'http://127.0.0.1:5000';
const headers = { 'Content-Type': 'application/json' };

// --- SUB-COMPONENTS ---

const RiskMeter = ({ score, isCritical }) => {
    const radius = 70;
    const stroke = 12;
    const normalizedRadius = radius - stroke * 2;
    const circumference = normalizedRadius * 2 * Math.PI;
    const strokeDashoffset = circumference - (score / 100) * circumference;

    const color = isCritical ? 'var(--bold-yellow)' : (score > 70 ? '#ef4444' : (score > 40 ? 'var(--bold-yellow)' : '#818cf8'));

    return (
        <div className="risk-meter-container">
            <svg height={radius * 2} width={radius * 2}>
                <circle
                    stroke="rgba(255,255,255,0.1)"
                    fill="transparent"
                    strokeWidth={stroke}
                    r={normalizedRadius}
                    cx={radius}
                    cy={radius}
                />
                <circle
                    stroke={color}
                    fill="transparent"
                    strokeDasharray={circumference + ' ' + circumference}
                    style={{ strokeDashoffset, transition: 'stroke-dashoffset 0.5s ease-in-out, stroke 0.3s' }}
                    strokeWidth={stroke}
                    strokeLinecap="round"
                    r={normalizedRadius}
                    cx={radius}
                    cy={radius}
                />
            </svg>
            <div className="meter-content">
                <span className="meter-label">{isCritical ? 'CRITICAL' : 'RISK'}</span>
                <span className="meter-score" style={{ color }}>{score}%</span>
            </div>
            {isCritical && <div className="critical-overlay-glow"></div>}
        </div>
    );
};

const CustomSlider = ({ label, min, max, value, onChange, onDragEnd, unit = "" }) => {
    const percentage = ((value - min) / (max - min)) * 100;
    
    return (
        <div className="custom-slider-unit">
            <label>{label}</label>
            <div className="slider-wrapper">
                <div className="value-pill" style={{ left: `calc(${percentage}% + (${8 - percentage * 0.15}px))` }}>
                    {value}{unit}
                </div>
                <input 
                    type="range" 
                    min={min} 
                    max={max} 
                    value={value} 
                    onChange={(e) => onChange(parseInt(e.target.value))}
                    onMouseUp={onDragEnd}
                    onTouchEnd={onDragEnd}
                    className="v10-range-input"
                />
                <div className="slider-track-fill" style={{ width: `${percentage}%` }}></div>
            </div>
        </div>
    );
};

const ToggleCard = ({ label, active, onClick, size = "normal" }) => (
    <div 
        className={`glass-toggle-card ${active ? 'active' : ''} ${size}`} 
        onClick={onClick}
    >
        <span className="card-label">{label}</span>
        {active && <div className="card-dot"></div>}
    </div>
);

function App() {
    const [view, setView] = useState('home');
    const [error, setError] = useState(null);
    const [currentUser, setCurrentUser] = useState(localStorage.getItem('bps_user') || '');
    const [notification, setNotification] = useState(null);
    const [isOptimizing, setIsOptimizing] = useState(false);

    // --- ANALYSIS STATE ---
    const [stats, setStats] = useState({
        hours_worked: 40,
        mh_resources: 'No',
        wlb_rating: 2,
        isolation: 1,
        sleep_quality: 'Average'
    });

    const [routine, setRoutine] = useState([
        { id: 't1', start: '09:00', end: '11:00', type: 0, title: 'Deep Work' },
        { id: 't2', start: '11:00', end: '11:30', type: 1, title: 'Tea/Coffee' },
        { id: 't3', start: '11:30', end: '13:30', type: 0, title: 'Strategic Planning' }
    ]);

    const [results, setResults] = useState(null);

    // --- REAL-TIME RISK LOGIC ---
    const liveRisk = useMemo(() => {
        const { hours_worked, sleep_quality, wlb_rating, isolation, mh_resources } = stats;
        
        if (hours_worked >= 50 && sleep_quality === 'Poor') {
            return { score: 95, isCritical: true, level: 'High' };
        }

        let score = 0;
        score += (hours_worked - 20) / 60 * 40;
        score += (3 - wlb_rating) / 3 * 15;
        score += isolation / 3 * 15;
        if (sleep_quality === 'Poor') score += 20;
        else if (sleep_quality === 'Average') score += 10;
        if (mh_resources === 'No') score += 10;

        score = Math.min(Math.round(score), 100);
        let level = 'Healthy';
        if (score >= 65) level = 'High';
        else if (score >= 45) level = 'Moderate';

        return { score, isCritical: score > 90, level };
    }, [stats]);

    // --- OVERLOAD SCANNER ---
    const getDurationMins = (start, end) => {
        const [sh, sm] = start.split(':').map(Number);
        const [eh, em] = end.split(':').map(Number);
        let dur = (eh * 60 + em) - (sh * 60 + sm);
        if (dur < 0) dur += 24 * 60;
        return dur;
    };

    const overloadedTasks = useMemo(() => {
        // If system is healthy, don't flag overloads aggressively
        if (liveRisk.level === 'Healthy') return new Set();
        
        const overloaded = new Set();
        routine.forEach(t => {
            if (t.type === 0 && getDurationMins(t.start, t.end) > 90) {
                overloaded.add(t.id);
            }
        });
        return overloaded;
    }, [routine, liveRisk.level]);


    // --- ACTIONS ---
    const showNotification = (msg) => {
        setNotification(msg);
        setTimeout(() => setNotification(null), 4000);
    };

    const handleStatChange = (key, val) => setStats(p => ({ ...p, [key]: val }));

    const handleLogin = (e) => {
        e.preventDefault();
        const user = e.target.username.value.trim();
        if (user) {
            localStorage.setItem('bps_user', user);
            setCurrentUser(user);
            setView('home');
        }
    };

    const handleLogout = () => {
        localStorage.removeItem('bps_user');
        setCurrentUser('');
        setView('login');
    };

    const runAnalysis = async () => {
        try {
            const payload = { 
                user_id: currentUser, 
                schedule: routine, 
                ...stats 
            };
            const response = await axios.post(`${BACKEND_URL}/api/predict`, payload, { headers });
            setResults(response.data);
            if (response.data.optimized_routine) {
                 setRoutine(response.data.optimized_routine);
            }
            if (response.data.optimization_triggered) {
                showNotification('Antigravity AI: Routine Optimized for Burnout Prevention');
            }
        } catch (err) {
            console.error("Prediction Sync Failure:", err);
        }
    };

    const runOptimization = async () => {
         setIsOptimizing(true);
         try {
            const payload = { 
                user_id: currentUser, 
                schedule: routine, 
                optimize: true,
                ...stats 
            };
            const response = await axios.post(`${BACKEND_URL}/api/predict`, payload, { headers });
            
            setTimeout(() => {
                setResults(response.data);
                if (response.data.optimized_routine) {
                    setRoutine([...response.data.optimized_routine]);
                }
                setIsOptimizing(false);
                showNotification('DigiFatigueBeaters AI: Routine Optimized for Burnout Prevention');
            }, 800);
            
         } catch (err) {
             console.error(err);
             setIsOptimizing(false);
         }
    };

    const addActivity = (typeCode) => {
        const lastTask = routine[routine.length - 1];
        const nextStart = lastTask ? lastTask.end : '09:00';
        const [h, m] = nextStart.split(':').map(Number);
        const endH = (h + 1).toString().padStart(2, '0');
        const nextEnd = `${endH}:${m.toString().padStart(2, '0')}`;

        setRoutine([...routine, {
            id: `usr_${Date.now()}`,
            start: nextStart,
            end: nextEnd,
            type: typeCode,
            title: ''
        }]);
    };

    const handleTaskUpdate = (id, field, val) => {
        setRoutine(prev => {
            const index = prev.findIndex(t => t.id === id);
            if (index === -1) return prev;
            const newTasks = [...prev];
            newTasks[index] = { ...newTasks[index], [field]: val };
            
            // SEQUENTIAL CHAINING: End = Next Start
            if (field === 'end' && index < newTasks.length - 1) {
                newTasks[index + 1] = { ...newTasks[index + 1], start: val };
            }
            return newTasks;
        });
    };

    // Calculate Routine Graph Data
    const routineData = useMemo(() => {
        return routine.map(t => {
            let duration = getDurationMins(t.start, t.end);
            return {
                name: t.title || (t.type === 0 ? 'Work' : 'Break'),
                duration: duration > 0 ? duration : 30,
                type: t.type
            };
        });
    }, [routine]);

    useEffect(() => { if (!currentUser) setView('login'); }, [currentUser]);

    // Initial load sync
    useEffect(() => {
        if (currentUser && view === 'home') {
             runAnalysis();
        }
    // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [currentUser]);


    return (
        <div className="v10-shell">
            <div className="slate-blue-backdrop"></div>

            {notification && (
                <div className="ai-toast">
                    {notification}
                </div>
            )}

            <header className="v10-header">
               <div className="system-stamp">
                <span className="brand">DigiFatigueBeaters</span>
                <span className="status-node">USER: {currentUser || 'PENDING'}</span>
                <span className="protocol">System Activated!</span>
               </div>
              {currentUser && <button className="v10-logout" onClick={handleLogout}>Terminate</button>}
            </header>

            <main className="v10-main">
                {view === 'login' && (
                    <div className="v10-auth-screen">
                        <section className="v10-card auth-card">
                            <h1>Initialization</h1>
                            <form className="v10-form" onSubmit={handleLogin}>
                                <input name="username" type="text" placeholder="Identity..." required />
                                <button type="submit" className="v10-btn yellow-btn">Activate</button>
                            </form>
                        </section>
                    </div>
                )}

                {view === 'home' && (
                    <div className="v10-home-view">
                        <section className="v10-hero">
                            <h1 className="bold-yellow-tagline">PROTOCOL 10.0: RIPPLE ENGINE ACTIVE.</h1>
                            <p className="v10-subtitle">RECOVERY SYSTEM ACTIVE</p>
                        </section>
                        <div className="v10-hub-grid">
                            <div className="v10-card hub-card glassmorphic" onClick={() => setView('analysis')}>
                                <h2>Burnout Matrix</h2>
                                <p>Interactive Immediate-Sync Interface.</p>
                                <span className="action-link">Open Matrix →</span>
                            </div>
                            <div className="v10-card hub-card glassmorphic" onClick={() => setView('routine')}>
                                <h2>Routine Chaining</h2>
                                <p>Sequence Visualization Guard.</p>
                                <span className="action-link">Sync Routine →</span>
                            </div>
                        </div>
                    </div>
                )}

                {view === 'analysis' && (
                    <div className="v10-analysis-view">
                        <div className="analysis-header">
                            <h1 className="bold-yellow-tagline small">Matrix Recovery</h1>
                            <button className="back-btn-ghost" onClick={() => setView('home')}>← Status Hub</button>
                        </div>

                        <div className="matrix-layout">
                            <div className="matrix-controls">
                                <section className="v10-card control-section glass">
                                    <h3>Temporal Inputs</h3>
                                    <CustomSlider 
                                        label="System Load (Hours/Week)" 
                                        min={20} max={80} 
                                        value={stats.hours_worked} 
                                        onChange={(v) => handleStatChange('hours_worked', v)}
                                        onDragEnd={runAnalysis}
                                        unit="h"
                                    />
                                    <CustomSlider 
                                        label="Balance Rating" 
                                        min={0} max={3} 
                                        value={stats.wlb_rating} 
                                        onChange={(v) => handleStatChange('wlb_rating', v)}
                                        onDragEnd={runAnalysis}
                                    />
                                    <CustomSlider 
                                        label="Isolation Factor" 
                                        min={0} max={3} 
                                        value={stats.isolation} 
                                        onChange={(v) => handleStatChange('isolation', v)}
                                        onDragEnd={runAnalysis}
                                    />
                                </section>

                                <section className="v10-card control-section glass">
                                    <h3>Resource Toggles</h3>
                                    <div className="toggle-group-label">Mental Health Resources</div>
                                    <div className="toggle-row">
                                        <ToggleCard 
                                            label="Insecure" 
                                            active={stats.mh_resources === 'No'} 
                                            onClick={() => { handleStatChange('mh_resources', 'No'); runAnalysis(); }}
                                            size="wide"
                                        />
                                        <ToggleCard 
                                            label="Secure" 
                                            active={stats.mh_resources === 'Yes'} 
                                            onClick={() => { handleStatChange('mh_resources', 'Yes'); runAnalysis(); }}
                                            size="wide"
                                        />
                                    </div>

                                    <div className="toggle-group-label" style={{ marginTop: '2rem' }}>Sleep Quality</div>
                                    <div className="toggle-column">
                                        {['Poor', 'Average', 'Good'].map(q => (
                                            <ToggleCard 
                                                key={q}
                                                label={q} 
                                                active={stats.sleep_quality === q} 
                                                onClick={() => { handleStatChange('sleep_quality', q); runAnalysis(); }}
                                                size="vertical"
                                            />
                                        ))}
                                    </div>
                                </section>
                            </div>

                            <div className="matrix-visualizer">
                                <div className="v10-card visualizer-card glass">
                                    <h3>Real-Time Forecast</h3>
                                    <RiskMeter score={results?.burnout_risk?.score || liveRisk.score} isCritical={results?.burnout_risk?.score >= 90 || liveRisk.isCritical} />
                                    {(results?.burnout_risk?.score >= 90 || liveRisk.isCritical) && (
                                        <div className="critical-warning">
                                            <span className="warning-text">CRITICAL OVERLOAD</span>
                                            <p>Protocol 10.0 Fallback Guard Active.</p>
                                        </div>
                                    )}
                                    <button className="v10-btn yellow-btn massive" style={{ marginTop: '3rem' }} onClick={() => setView('routine')}>
                                        Sync Routine →
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {view === 'routine' && (
                    <div className="v10-routine-view">
                        <div className="analysis-header">
                            <h1 className="bold-yellow-tagline small">Routine Chaining</h1>
                            <button className="back-btn-ghost" onClick={() => setView('analysis')}>← Matrix</button>
                        </div>
                        
                        <div className="routine-layout">
                            <section className="v10-card routine-card glass">
                                <div className="routine-header">
                                    <h3>Temporal Sequence</h3>
                                    <div className="add-group">
                                        <button className="add-btn work" onClick={() => addActivity(0)}>+ WORK</button>
                                        <button className="add-btn break" onClick={() => addActivity(1)}>+ BREAK</button>
                                    </div>
                                </div>
                                <div className="chain-list">
                                    {routine.map((t) => (
                                        <div key={t.id} className={`chain-item ${t.type === 0 ? 'work-item' : 'break-item'} glass ${overloadedTasks.has(t.id) ? 'overload-zone' : ''} ${t.is_injected ? 'injected-break' : ''}`}>
                                            <input type="time" value={t.start} readOnly className="time-readonly" />
                                            <span className="arrow">≫</span>
                                            <input type="time" value={t.end} onChange={(e) => handleTaskUpdate(t.id, 'end', e.target.value)} />
                                            <input type="text" placeholder="..." value={t.title} onChange={(e) => handleTaskUpdate(t.id, 'title', e.target.value)} className="title-field" />
                                            <button className="row-del" onClick={() => setRoutine(routine.filter(item => item.id !== t.id))}>×</button>
                                        </div>
                                    ))}
                                </div>
                                <button className="v10-btn theme-btn massive" onClick={runOptimization} disabled={isOptimizing}>
                                    {isOptimizing ? <span className="btn-spinner"></span> : 'Smart Suggest (4:1 Ratio)'}
                                </button>
                            </section>

                            <section className="v10-card graph-card glass">
                                <h3>Sequence Visualization</h3>
                                <div className="routine-graph-container">
                                    <ResponsiveContainer width="100%" height={300}>
                                        <BarChart data={routineData} layout="vertical">
                                            <XAxis type="number" hide />
                                            <YAxis dataKey="name" type="category" stroke="#94a3b8" fontSize={12} width={100} />
                                            <Tooltip cursor={{ fill: 'transparent' }} content={({ active, payload }) => {
                                                if (active && payload && payload.length) {
                                                    return (
                                                        <div className="custom-tooltip glass">
                                                            <p>{payload[0].payload.name}</p>
                                                            <p>{payload[0].value} mins</p>
                                                        </div>
                                                    );
                                                }
                                                return null;
                                            }} />
                                            <Bar dataKey="duration" radius={[0, 4, 4, 0]}>
                                                {routineData.map((entry, index) => (
                                                    <Cell key={`cell-${index}`} fill={entry.type === 0 ? '#818cf8' : '#facc15'} />
                                                ))}
                                            </Bar>
                                        </BarChart>
                                    </ResponsiveContainer>
                                </div>
                                <p className="graph-hint">Blue: Work // Yellow: Break</p>
                                
                                {results && results.burnout_risk && (
                                     <div className="results-graph-mini" style={{marginTop: '2rem'}}>
                                          <h4 style={{fontSize: '0.8rem', opacity: 0.6, marginBottom: '1rem', textTransform: 'uppercase'}}>Trend Graph Sync</h4>
                                          <ResponsiveContainer width="100%" height={120}>
                                              <AreaChart data={results.burnout_risk.trend}>
                                                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                                                  <XAxis dataKey="time" stroke="#94a3b8" fontSize={10} />
                                                  <Area type="monotone" dataKey="risk" stroke="var(--bold-yellow)" fill="var(--yellow-glow)" />
                                              </AreaChart>
                                          </ResponsiveContainer>
                                     </div>
                                )}
                            </section>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}

export default App;
