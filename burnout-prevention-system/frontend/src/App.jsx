import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

// Update this line with your new Terminal 4 URL
// Change this line to match Terminal 4
const BACKEND_URL = 'https://full-queens-rule.loca.lt';

// Common headers to bypass the localtunnel landing page for API calls
const headers = {
    'bypass-tunnel-reminder': 'true',
    'Content-Type': 'application/json'
};

function App() {
    const [inputText, setInputText] = useState('09:00 - 10:00: Breakfast\n10:30 - 12:00: Deep Work\n13:00 - 14:00: Lunch');
    const [jdr, setJdr] = useState({
        workload: 45,
        social_support: 5,
        wlb: 5
    });

    const jdrConfig = {
        workload: { min: 30, max: 59, step: 1, label: "WORK HOURS / WEEK" },
        social_support: { min: 1, max: 10, step: 0.1, label: "SOCIAL SUPPORT (1-10)" },
        wlb: { min: 1, max: 10, step: 0.1, label: "WLB SCORE (1-10)" }
    };

    const [history, setHistory] = useState([]);
    const [results, setResults] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [meterWidth, setMeterWidth] = useState(0);

    const fetchHistory = async () => {
        try {
            const response = await axios.get(`${BACKEND_URL}/api/history?days=7`, { headers });
            setHistory(response.data);
        } catch (err) {
            console.error("Failed to fetch history:", err);
        }
    };

    useEffect(() => {
        fetchHistory();
    }, []);

    useEffect(() => {
        if (results) {
            const timer = setTimeout(() => {
                setMeterWidth(results.burnout_risk.score);
            }, 100);
            fetchHistory();
            return () => clearTimeout(timer);
        } else {
            setMeterWidth(0);
        }
    }, [results]);

    const handleJdrChange = (key, value) => {
        setJdr(prev => ({ ...prev, [key]: parseFloat(value) }));
    };

    const handleOptimize = async () => {
        setLoading(true);
        setError(null);
        setMeterWidth(0);
        try {
            const lines = inputText.trim().split('\n');
            const schedule = lines.map(line => {
                const match = line.match(/(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})[:\s]+(.*)/);
                if (match) {
                    return {
                        start: match[1],
                        end: match[2],
                        title: match[3].trim()
                    };
                }
                return null;
            }).filter(item => item !== null);

            if (schedule.length === 0) {
                throw new Error("Invalid format. Use 'HH:MM - HH:MM: Title'");
            }

            const response = await axios.post(`${BACKEND_URL}/api/analyze`, {
                schedule,
                ...jdr
            }, { headers });
            
            setResults(response.data);
        } catch (err) {
            setError(err.message || "Failed to optimize schedule");
        } finally {
            setLoading(false);
        }
    };

    const getRiskColor = (level) => {
        if (level === 'High') return '#ff4d4d';
        if (level === 'Moderate') return '#ffa500';
        return '#4ade80';
    };

    const getNudge = (results) => {
        const { features, reason } = results.burnout_risk;
        if (reason) return reason;
        if (features.workload > 50) return "Your weekly work hours are significantly above average. We've prioritized deep recovery blocks.";
        if (features.wlb < 4) return "Work-life balance is low. Ensure you disconnect completely during the suggested prevention periods.";
        if (features.social_support < 4) return "Social support baseline is low. Consider reaching out to your manager or peers today.";
        return "Self-care is a priority. We've injected micro-habits based on real workplace data patterns.";
    };

    const renderChart = () => {
        if (history.length < 2) return <p className="chart-empty">Need more data points to track trends...</p>;
        const width = 800;
        const height = 150;
        const padding = 20;
        const points = history.map((p, i) => {
            const x = (i / (history.length - 1)) * (width - padding * 2) + padding;
            const y = height - (p.risk_score / 100 * (height - padding * 2)) - padding;
            return `${x},${y}`;
        }).join(' ');

        return (
            <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} className="trend-chart">
                <polyline fill="none" stroke="#4ade80" strokeWidth="3" points={points} />
                {history.map((p, i) => {
                    const x = (i / (history.length - 1)) * (width - padding * 2) + padding;
                    const y = height - (p.risk_score / 100 * (height - padding * 2)) - padding;
                    return <circle key={i} cx={x} cy={y} r="4" fill={getRiskColor(p.risk_level)} />;
                })}
            </svg>
        );
    };

    return (
        <div className="container">
            <header>
                <h1>Proactive Burnout Prevention System</h1>
                <p>Analyze your risk and burnout-proof your schedule using AI and JD-R principles.</p>
            </header>
            <main>
                <div className="trend-analysis-section">
                    <h3>7-Day Burnout Risk Trend</h3>
                    <div className="chart-container">{renderChart()}</div>
                </div>
                <div className="jdr-section">
                    <h3>Real-World Metrics</h3>
                    <div className="sliders">
                        {Object.keys(jdr).map(key => (
                            <div key={key} className="slider-group">
                                <label>{jdrConfig[key].label}: {jdr[key]}</label>
                                <input
                                    type="range"
                                    min={jdrConfig[key].min}
                                    max={jdrConfig[key].max}
                                    step={jdrConfig[key].step}
                                    value={jdr[key]}
                                    onChange={(e) => handleJdrChange(key, e.target.value)}
                                />
                            </div>
                        ))}
                    </div>
                </div>
                <div className="input-section">
                    <h3>Input Schedule</h3>
                    <textarea
                        placeholder="09:00 - 10:00: Breakfast&#10;10:30 - 12:00: Deep Work"
                        value={inputText}
                        onChange={(e) => setInputText(e.target.value)}
                    />
                    <button onClick={handleOptimize} disabled={loading}>
                        {loading ? 'Analyzing...' : 'Analyze & Optimize'}
                    </button>
                    {error && <p className="error">{error}</p>}
                </div>
                {results && (
                    <div className="results-container">
                        <div className="risk-meter-wrapper">
                            <div className="meter-header">
                                <h3>Risk Level: <span style={{ color: getRiskColor(results.burnout_risk.level) }}>{results.burnout_risk.level}</span></h3>
                                <span>{results.burnout_risk.score}%</span>
                            </div>
                            <div className="meter-base">
                                <div
                                    className="meter-fill"
                                    style={{
                                        width: `${meterWidth}%`,
                                        backgroundColor: getRiskColor(results.burnout_risk.level)
                                    }}
                                ></div>
                            </div>
                        </div>
                        {results.burnout_risk.level !== 'Low' && (
                            <div className="nudge-card" style={{ borderLeft: `5px solid ${getRiskColor(results.burnout_risk.level)}` }}>
                                <div className="nudge-icon">💡</div>
                                <div className="nudge-content">
                                    <h4>Personalized Nudge</h4>
                                    <p>{getNudge(results)}</p>
                                </div>
                            </div>
                        )}
                        <div className="risk-summary-banner" style={{ backgroundColor: results.optimization_triggered ? 'rgba(74, 222, 128, 0.1)' : 'rgba(255,255,255,0.05)' }}>
                            <p>{results.optimization_triggered ? '✅ Burnout-proofing triggered: Exercises injected.' : 'ℹ️ Risk baseline manageable. Schedule remains tight.'}</p>
                        </div>
                        <div className="results-section">
                            <div className="column">
                                <h3>Original</h3>
                                <div className="schedule-list">
                                    {results.original.map((item, i) => (
                                        <div key={i} className="event-card">
                                            <span className="time">{item.start} - {item.end}</span>
                                            <span className="title">{item.title}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                            <div className="column">
                                <h3>Burnout-Proofed</h3>
                                <div className="schedule-list">
                                    {results.modified.map((item, i) => (
                                        <div key={i} className={`event-card ${item.type === 'prevention' ? 'prevention' : ''}`}>
                                            <span className="time">{item.start} - {item.end}</span>
                                            <span className="title">{item.title}</span>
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