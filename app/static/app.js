/* ═══════════════════════════════════════════════════
   CASCADE AGENT — Dynamic Dashboard JavaScript
   ═══════════════════════════════════════════════════ */

const API = '';  // Same origin

// (Old Particle System Removed)


// ─── Simple Canvas Chart ────────────────────────────

class MiniChart {
    constructor(canvas, options = {}) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.options = {
            padding: { top: 30, right: 20, bottom: 30, left: 50 },
            lineColor: '#00d4ff',
            thresholdColor: '#ff4444',
            bgGrid: 'rgba(255,255,255,0.03)',
            textColor: '#8a8aad',
            ...options
        };
        this.data = [];
        this.thresholdData = [];
        this.labels = [];
    }
    
    setData(data, thresholdData = [], labels = []) {
        this.data = data;
        this.thresholdData = thresholdData;
        this.labels = labels;
        this.draw();
    }
    
    draw() {
        const ctx = this.ctx;
        const w = this.canvas.width;
        const h = this.canvas.height;
        const p = this.options.padding;
        const chartW = w - p.left - p.right;
        const chartH = h - p.top - p.bottom;
        
        ctx.clearRect(0, 0, w, h);
        
        if (this.data.length < 2) {
            ctx.fillStyle = this.options.textColor;
            ctx.font = '12px Inter, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('Waiting for data...', w / 2, h / 2);
            return;
        }
        
        // Calculate bounds
        const allVals = [...this.data, ...this.thresholdData].filter(v => v !== undefined);
        let minVal = Math.min(...allVals) * 0.9;
        let maxVal = Math.max(...allVals) * 1.1;
        if (maxVal === minVal) { maxVal = minVal + 1; }
        
        const scaleX = (i) => p.left + (i / (this.data.length - 1)) * chartW;
        const scaleY = (v) => p.top + chartH - ((v - minVal) / (maxVal - minVal)) * chartH;
        
        // Draw grid
        ctx.strokeStyle = this.options.bgGrid;
        ctx.lineWidth = 1;
        for (let i = 0; i <= 4; i++) {
            const y = p.top + (chartH / 4) * i;
            ctx.beginPath();
            ctx.moveTo(p.left, y);
            ctx.lineTo(w - p.right, y);
            ctx.stroke();
            
            // Y-axis labels
            const val = maxVal - ((maxVal - minVal) / 4) * i;
            ctx.fillStyle = this.options.textColor;
            ctx.font = '10px JetBrains Mono, monospace';
            ctx.textAlign = 'right';
            ctx.fillText(val.toFixed(3), p.left - 8, y + 4);
        }
        
        // Draw threshold line
        if (this.thresholdData.length > 0) {
            ctx.beginPath();
            ctx.setLineDash([6, 4]);
            for (let i = 0; i < this.thresholdData.length; i++) {
                const x = scaleX(i);
                const y = scaleY(this.thresholdData[i]);
                if (i === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.strokeStyle = this.options.thresholdColor;
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.setLineDash([]);
        }
        
        // Draw gradient fill
        const gradient = ctx.createLinearGradient(0, p.top, 0, p.top + chartH);
        gradient.addColorStop(0, 'rgba(0, 212, 255, 0.15)');
        gradient.addColorStop(1, 'rgba(0, 212, 255, 0)');
        
        ctx.beginPath();
        ctx.moveTo(scaleX(0), p.top + chartH);
        for (let i = 0; i < this.data.length; i++) {
            ctx.lineTo(scaleX(i), scaleY(this.data[i]));
        }
        ctx.lineTo(scaleX(this.data.length - 1), p.top + chartH);
        ctx.closePath();
        ctx.fillStyle = gradient;
        ctx.fill();
        
        // Draw data line
        ctx.beginPath();
        for (let i = 0; i < this.data.length; i++) {
            const x = scaleX(i);
            const y = scaleY(this.data[i]);
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.strokeStyle = this.options.lineColor;
        ctx.lineWidth = 2.5;
        ctx.stroke();
        
        // Draw points
        for (let i = 0; i < this.data.length; i++) {
            const x = scaleX(i);
            const y = scaleY(this.data[i]);
            
            ctx.beginPath();
            ctx.arc(x, y, 3, 0, Math.PI * 2);
            ctx.fillStyle = this.options.lineColor;
            ctx.fill();
            
            // Glow on latest point
            if (i === this.data.length - 1) {
                ctx.beginPath();
                ctx.arc(x, y, 6, 0, Math.PI * 2);
                ctx.fillStyle = 'rgba(0, 212, 255, 0.3)';
                ctx.fill();
            }
        }
    }
}

class BarChart {
    constructor(canvas, options = {}) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.options = {
            padding: { top: 30, right: 20, bottom: 30, left: 50 },
            normalColor: 'rgba(0, 212, 255, 0.6)',
            fraudColor: 'rgba(255, 68, 68, 0.6)',
            thresholdColor: '#ff4444',
            textColor: '#8a8aad',
            ...options
        };
    }
    
    setData(errors, labels, threshold) {
        this.errors = errors;
        this.labels = labels;
        this.threshold = threshold;
        this.draw();
    }
    
    draw() {
        const ctx = this.ctx;
        const w = this.canvas.width;
        const h = this.canvas.height;
        const p = this.options.padding;
        const chartW = w - p.left - p.right;
        const chartH = h - p.top - p.bottom;
        
        ctx.clearRect(0, 0, w, h);
        
        if (!this.errors || this.errors.length === 0) {
            ctx.fillStyle = this.options.textColor;
            ctx.font = '12px Inter, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('Generate transactions to see error distribution', w / 2, h / 2);
            return;
        }
        
        const maxVal = Math.max(...this.errors, this.threshold || 0) * 1.15;
        const barWidth = Math.max(2, (chartW / this.errors.length) - 1);
        
        const scaleY = (v) => p.top + chartH - (v / maxVal) * chartH;
        
        // Draw grid
        ctx.strokeStyle = 'rgba(255,255,255,0.03)';
        ctx.lineWidth = 1;
        for (let i = 0; i <= 4; i++) {
            const y = p.top + (chartH / 4) * i;
            ctx.beginPath();
            ctx.moveTo(p.left, y);
            ctx.lineTo(w - p.right, y);
            ctx.stroke();
            
            const val = maxVal - (maxVal / 4) * i;
            ctx.fillStyle = this.options.textColor;
            ctx.font = '10px JetBrains Mono, monospace';
            ctx.textAlign = 'right';
            ctx.fillText(val.toFixed(3), p.left - 8, y + 4);
        }
        
        // Draw bars
        for (let i = 0; i < this.errors.length; i++) {
            const x = p.left + (i / this.errors.length) * chartW;
            const barH = (this.errors[i] / maxVal) * chartH;
            const y = p.top + chartH - barH;
            
            const isFraud = this.labels && this.labels[i] === 1;
            ctx.fillStyle = isFraud ? this.options.fraudColor : this.options.normalColor;
            ctx.fillRect(x, y, barWidth, barH);
        }
        
        // Draw threshold line
        if (this.threshold) {
            const threshY = scaleY(this.threshold);
            ctx.beginPath();
            ctx.setLineDash([6, 4]);
            ctx.moveTo(p.left, threshY);
            ctx.lineTo(w - p.right, threshY);
            ctx.strokeStyle = this.options.thresholdColor;
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.setLineDash([]);
            
            ctx.fillStyle = this.options.thresholdColor;
            ctx.font = '10px JetBrains Mono, monospace';
            ctx.textAlign = 'left';
            ctx.fillText(`Threshold: ${this.threshold.toFixed(4)}`, p.left + 4, threshY - 6);
        }
        
        // Legend
        ctx.fillStyle = this.options.normalColor;
        ctx.fillRect(w - 160, p.top, 10, 10);
        ctx.fillStyle = this.options.textColor;
        ctx.font = '10px Inter, sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText('Normal', w - 145, p.top + 9);
        
        ctx.fillStyle = this.options.fraudColor;
        ctx.fillRect(w - 80, p.top, 10, 10);
        ctx.fillStyle = this.options.textColor;
        ctx.fillText('Fraud', w - 65, p.top + 9);
    }
}


// ─── Global State ───────────────────────────────────

let monitoringChart = null;
let reconChart = null;
let historyChart = null;
let particleSystem = null;


// ─── Initialization ─────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    // Init 3D background
    if (typeof CyberpunkBackground !== 'undefined') {
        window.bg3d = new CyberpunkBackground('three-canvas');
    }
    
    // Init charts
    const monCanvas = document.getElementById('monitoring-chart');
    if (monCanvas) monitoringChart = new MiniChart(monCanvas);
    
    const reconCanvas = document.getElementById('recon-chart');
    if (reconCanvas) reconChart = new BarChart(reconCanvas);
    
    const histCanvas = document.getElementById('history-chart');
    if (histCanvas) historyChart = new MiniChart(histCanvas, { lineColor: '#c9a84c' });
    
    // Setup slider
    const rangeInput = document.getElementById('gen-count');
    const rangeValue = document.getElementById('gen-count-value');
    if (rangeInput && rangeValue) {
        rangeInput.addEventListener('input', () => {
            rangeValue.textContent = rangeInput.value;
        });
    }
    
    // Nav scroll behavior
    setupNavigation();
    
    // Animate stat counters
    animateCounters();
    
    // Setup scroll animations
    setupScrollAnimations();
    
    // Load initial data
    checkStatus();
    loadAttackVectors();
});


// ─── Navigation ─────────────────────────────────────

function setupNavigation() {
    const nav = document.getElementById('main-nav');
    const sections = document.querySelectorAll('.section');
    const navLinks = document.querySelectorAll('.nav-link');
    
    window.addEventListener('scroll', () => {
        // Shrink nav on scroll
        if (window.scrollY > 60) {
            nav.classList.add('scrolled');
        } else {
            nav.classList.remove('scrolled');
        }
        
        // Update active link
        let current = '';
        sections.forEach(section => {
            const top = section.offsetTop - 150;
            if (window.scrollY >= top) {
                current = section.getAttribute('id');
            }
        });
        
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('data-section') === current) {
                link.classList.add('active');
            }
        });
    });
}

function scrollToSection(id) {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}


// ─── Stat Counter Animation ─────────────────────────

function animateCounters() {
    document.querySelectorAll('.stat-number[data-target]').forEach(el => {
        const target = parseInt(el.getAttribute('data-target'));
        let current = 0;
        const duration = 1500;
        const start = performance.now();
        
        function tick(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            // Ease out cubic
            const eased = 1 - Math.pow(1 - progress, 3);
            current = Math.round(eased * target);
            el.textContent = current;
            if (progress < 1) requestAnimationFrame(tick);
        }
        
        // Start when visible
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    requestAnimationFrame(tick);
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });
        
        observer.observe(el);
    });
}


// ─── Scroll Animations ──────────────────────────────

function setupScrollAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
    
    document.querySelectorAll('.glass-card, .attack-card, .section-header').forEach(el => {
        el.classList.add('fade-in');
        observer.observe(el);
    });
}


// ─── API Calls ──────────────────────────────────────

async function checkStatus() {
    try {
        const res = await fetch(`${API}/api/status`);
        const data = await res.json();
        
        const dot = document.getElementById('system-status-dot');
        const text = document.getElementById('system-status-text');
        
        if (data.model_loaded) {
            dot.className = 'status-dot online';
            text.textContent = 'Model Active';
            
            // Update model info
            if (data.model_info) {
                updateModelInfo(data.model_info);
            }
        } else {
            dot.className = 'status-dot offline';
            text.textContent = 'Model Not Loaded';
        }
    } catch (err) {
        console.error('Status check failed:', err);
        const dot = document.getElementById('system-status-dot');
        const text = document.getElementById('system-status-text');
        dot.className = 'status-dot offline';
        text.textContent = 'Server Offline';
    }
}

function updateModelInfo(info) {
    const set = (id, val) => {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
    };
    
    set('model-params', info.num_parameters?.toLocaleString() || '—');
    set('model-seq-len', info.sequence_length || '—');
    set('model-threshold', info.threshold?.toFixed(6) || '—');
    set('model-device', info.device || '—');
    set('arch-input-size', `${info.input_size} features`);
    set('arch-output-size', `${info.input_size} features`);
}


async function loadAttackVectors() {
    try {
        const res = await fetch(`${API}/api/attack-vectors`);
        const data = await res.json();
        
        renderAttackGrid(data.attacks);
        populateAttackDropdown(data.attacks);
    } catch (err) {
        console.error('Failed to load attack vectors:', err);
    }
}

function renderAttackGrid(attacks) {
    const grid = document.getElementById('attack-grid');
    if (!grid) return;
    
    grid.innerHTML = attacks.map((attack, i) => {
        let diffColor = 'text-cyan-400 border-cyan-500/30 bg-cyan-500/10';
        if (attack.detection_difficulty === 'Hard') diffColor = 'text-amber-400 border-amber-500/30 bg-amber-500/10';
        if (attack.detection_difficulty === 'Expert') diffColor = 'text-rose-400 border-rose-500/30 bg-rose-500/10';
        
        return `
        <div class="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 backdrop-blur-xl hover:border-cyan-500/50 hover:bg-slate-800/80 transition-all cursor-pointer group fade-in" onclick="showAttackDetail('${attack.id}')" style="animation-delay: ${i * 0.06}s">
            <div class="flex justify-between items-start mb-4">
                <h3 class="text-lg font-bold text-white group-hover:text-cyan-400 transition-colors">${attack.name}</h3>
                <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase tracking-wider border ${diffColor}">
                    ${attack.detection_difficulty}
                </span>
            </div>
            <p class="text-sm text-slate-400 mb-6 line-clamp-3">${attack.description}</p>
            <div class="flex gap-2 flex-wrap">
                <span class="px-2.5 py-1 rounded-md bg-slate-950/60 border border-slate-800 text-[11px] font-mono text-slate-300 flex items-center gap-1.5">
                    <i data-lucide="zap" class="w-3 h-3 text-cyan-400"></i> ${attack.typical_velocity}
                </span>
                <span class="px-2.5 py-1 rounded-md bg-slate-950/60 border border-slate-800 text-[11px] font-mono text-slate-300 flex items-center gap-1.5">
                    <i data-lucide="radio" class="w-3 h-3 text-indigo-400"></i> ${attack.channel.split('/')[0].trim()}
                </span>
            </div>
        </div>
    `}).join('');
    
    lucide.createIcons();
    
    // Trigger scroll animations on newly created cards
    setTimeout(() => {
        document.querySelectorAll('.fade-in').forEach(el => {
            el.classList.add('visible');
        });
    }, 100);
}

function populateAttackDropdown(attacks) {
    const select = document.getElementById('gen-attack-type');
    if (!select) return;
    
    attacks.forEach(attack => {
        const option = document.createElement('option');
        option.value = attack.id;
        option.textContent = attack.name;
        select.appendChild(option);
    });
}

async function showAttackDetail(attackId) {
    try {
        const res = await fetch(`${API}/api/attack-vectors/${attackId}`);
        const data = await res.json();
        
        let diffColor = 'text-cyan-400 border-cyan-500/30 bg-cyan-500/10';
        if (data.detection_difficulty === 'Hard') diffColor = 'text-amber-400 border-amber-500/30 bg-amber-500/10';
        if (data.detection_difficulty === 'Expert') diffColor = 'text-rose-400 border-rose-500/30 bg-rose-500/10';

        const content = document.getElementById('modal-content');
        content.innerHTML = `
            <div class="flex items-start justify-between mb-6 border-b border-slate-800 pb-4">
                <h2 class="text-2xl font-black text-white">${data.name}</h2>
            </div>
            
            <div class="flex flex-wrap gap-2 mb-6">
                <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase tracking-wider border ${diffColor}">
                    ${data.detection_difficulty} detection
                </span>
                <span class="px-2.5 py-1 rounded-md bg-slate-800/60 border border-slate-700 text-[11px] font-mono text-slate-300">
                    ⚡ ${data.typical_velocity}
                </span>
                <span class="px-2.5 py-1 rounded-md bg-slate-800/60 border border-slate-700 text-[11px] font-mono text-slate-300">
                    📡 ${data.channel}
                </span>
                ${data.mitre_mapping ? `
                <span class="px-2.5 py-1 rounded-md bg-indigo-900/40 border border-indigo-700/50 text-[11px] font-mono text-indigo-300">
                    🎯 ${data.mitre_mapping}
                </span>` : ''}
            </div>
            
            <div class="mb-6">
                <h4 class="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Description</h4>
                <p class="text-slate-300 leading-relaxed">${data.description}</p>
            </div>
            
            <div class="mb-6 p-4 rounded-xl bg-cyan-950/20 border border-cyan-900/50">
                <h4 class="text-xs font-bold text-cyan-500 uppercase tracking-wider mb-2 flex items-center gap-2">
                    <i data-lucide="cpu" class="w-4 h-4"></i> GenAI Element
                </h4>
                <p class="text-slate-300 text-sm leading-relaxed">${data.genai_element}</p>
            </div>
            
            <div class="mb-6 p-4 rounded-xl bg-rose-950/20 border border-rose-900/50">
                <h4 class="text-xs font-bold text-rose-400 uppercase tracking-wider mb-2 flex items-center gap-2">
                    <i data-lucide="alert-triangle" class="w-4 h-4"></i> Real-World Impact
                </h4>
                <p class="text-slate-300 text-sm leading-relaxed">${data.real_world_impact}</p>
            </div>
            
            <div>
                <h4 class="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Sample Parameters</h4>
                <div class="bg-slate-950 p-4 rounded-xl border border-slate-800 font-mono text-xs overflow-x-auto">
                    ${Object.entries(data.sample_parameters).map(([k, v]) => 
                        `<div class="mb-1"><span class="text-cyan-400">${k}</span>: <span class="text-emerald-400">${typeof v === 'number' ? v.toFixed(4) : v}</span></div>`
                    ).join('')}
                </div>
            </div>
        `;
        
        lucide.createIcons();
        
        const modal = document.getElementById('attack-modal');
        modal.classList.remove('hidden');
        modal.classList.add('flex');
    } catch (err) {
        console.error('Failed to load attack detail:', err);
    }
}

function closeModal() {
    const modal = document.getElementById('attack-modal');
    modal.classList.remove('flex');
    modal.classList.add('hidden');
}

// Close modal on overlay click
document.addEventListener('click', (e) => {
    if (e.target.id === 'attack-modal') {
        closeModal();
    }
});

// Close modal on Escape
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeModal();
});


// ─── Generate Transactions ──────────────────────────

async function generateTransactions() {
    const btn = document.getElementById('btn-generate');
    const status = document.getElementById('gen-status');
    
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Generating...';
    status.textContent = 'Sending request...';
    
    try {
        const attackType = document.getElementById('gen-attack-type').value;
        const count = parseInt(document.getElementById('gen-count').value);
        
        const res = await fetch(`${API}/api/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                attack_type: attackType,
                num_transactions: count
            })
        });
        
        const data = await res.json();
        
        if (data.error) {
            status.textContent = `Error: ${data.error}`;
            status.style.color = '#ff4444';
            return;
        }
        
        // Update metrics
        updateMetrics(data.metrics);
        
        // Update reconstruction error chart
        if (reconChart && data.recon_errors) {
            reconChart.setData(data.recon_errors, data.labels, data.metrics.threshold);
        }
        
        // Update monitoring chart
        if (monitoringChart && data.monitoring) {
            monitoringChart.setData(
                data.monitoring.reconstruction_errors,
                data.monitoring.thresholds
            );
        }
        
        // Update transaction table
        updateTransactionTable(data.transactions);
        
        // Update score rings
        updateScoreRings(data.metrics);
        
        status.textContent = `Generated ${count} transactions • ${data.metrics.anomalies_detected} anomalies detected`;
        status.style.color = '#00e676';
        
    } catch (err) {
        console.error('Generate failed:', err);
        status.textContent = `Error: ${err.message}`;
        status.style.color = '#ff4444';
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-icon">⚡</span> Generate & Detect';
    }
}

function updateMetrics(metrics) {
    const update = (id, value, maxVal = 1) => {
        const card = document.getElementById(id);
        if (!card) return;
        
        const valEl = card.querySelector('.metric-value');
        const fillEl = card.querySelector('.metric-fill');
        
        if (valEl) valEl.textContent = typeof value === 'number' && value <= 1 ? value.toFixed(4) : value;
        if (fillEl) fillEl.style.width = `${(value / maxVal) * 100}%`;
    };
    
    update('metric-precision', metrics.precision);
    update('metric-recall', metrics.recall);
    update('metric-f1', metrics.f1_score);
    update('metric-fp', metrics.false_positives, Math.max(metrics.total_transactions, 1));
}

function updateTransactionTable(transactions) {
    const tbody = document.getElementById('tx-tbody');
    if (!tbody || !transactions) return;
    
    tbody.innerHTML = transactions.map(tx => {
        let statusClass = '';
        let statusText = '';
        
        if (tx.is_fraud && tx.detected) { statusClass = 'chip-tp'; statusText = 'TP'; }
        else if (!tx.is_fraud && !tx.detected) { statusClass = 'chip-tn'; statusText = 'TN'; }
        else if (!tx.is_fraud && tx.detected) { statusClass = 'chip-fp'; statusText = 'FP'; }
        else { statusClass = 'chip-fn'; statusText = 'FN'; }
        
        return `<tr>
            <td style="font-family: var(--font-mono)">${tx.id}</td>
            <td>$${tx.amount.toFixed(2)}</td>
            <td class="${tx.is_fraud ? 'td-fraud' : 'td-normal'}">${tx.is_fraud ? 'FRAUD' : 'Normal'}</td>
            <td class="${tx.detected ? 'td-detected' : ''}">${tx.detected ? 'Yes' : 'No'}</td>
            <td style="font-family: var(--font-mono)">${tx.error.toFixed(6)}</td>
            <td><span class="status-chip ${statusClass}">${statusText}</span></td>
        </tr>`;
    }).join('');
}

function updateScoreRings(metrics) {
    const updateRing = (id, value) => {
        const ring = document.getElementById(id);
        if (!ring) return;
        
        const circle = ring.querySelector('.ring-fill');
        const label = ring.querySelector('.ring-label');
        
        const circumference = 2 * Math.PI * 45; // r = 45
        const offset = circumference - (value * circumference);
        
        circle.style.strokeDashoffset = offset;
        label.textContent = `${(value * 100).toFixed(0)}%`;
    };
    
    updateRing('ring-precision', metrics.precision || 0);
    updateRing('ring-recall', metrics.recall || 0);
    updateRing('ring-f1', metrics.f1_score || 0);
}


// ─── Closed-Loop Iteration ──────────────────────────

async function runIteration() {
    const btn = document.getElementById('btn-run-iteration');
    const steps = ['step-generate', 'step-detect', 'step-evade', 'step-retrain'];
    
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Running...';
    
    // Animate pipeline steps
    for (const stepId of steps) {
        const stepEl = document.getElementById(stepId);
        stepEl.classList.remove('completed');
    }
    
    // Animate first step
    let currentStep = 0;
    const stepInterval = setInterval(() => {
        if (currentStep > 0) {
            document.getElementById(steps[currentStep - 1]).classList.remove('active');
            document.getElementById(steps[currentStep - 1]).classList.add('completed');
        }
        if (currentStep < steps.length) {
            document.getElementById(steps[currentStep]).classList.add('active');
            currentStep++;
        } else {
            clearInterval(stepInterval);
        }
    }, 600);
    
    try {
        const res = await fetch(`${API}/api/run-iteration`, { method: 'POST' });
        const data = await res.json();
        
        if (data.error) {
            console.error('Iteration error:', data.error);
            return;
        }
        
        // Complete all steps
        clearInterval(stepInterval);
        steps.forEach(s => {
            document.getElementById(s).classList.remove('active');
            document.getElementById(s).classList.add('completed');
        });
        
        // Add iteration to log
        addIterationEntry(data);
        
        // Update history chart
        updateHistoryChart();
        
    } catch (err) {
        console.error('Iteration failed:', err);
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-icon">🔄</span> Run Iteration';
    }
}

function addIterationEntry(data) {
    const log = document.getElementById('iteration-log');
    const emptyState = log.querySelector('.empty-state');
    if (emptyState) emptyState.remove();
    
    const ma = data.metrics_after;
    const entry = document.createElement('div');
    entry.className = 'iteration-entry';
    entry.innerHTML = `
        <div class="iter-header">
            <span class="iter-number">Iteration #${data.iteration}</span>
            <span style="font-size: 0.75rem; color: var(--text-muted)">Evasions: ${data.evasion_count}</span>
        </div>
        <div class="iter-metrics">
            <div class="iter-metric">
                <div class="iter-metric-label">Precision</div>
                <div class="iter-metric-value">${ma.precision?.toFixed(4) || '—'}</div>
            </div>
            <div class="iter-metric">
                <div class="iter-metric-label">Recall</div>
                <div class="iter-metric-value">${ma.recall?.toFixed(4) || '—'}</div>
            </div>
            <div class="iter-metric">
                <div class="iter-metric-label">F1 Score</div>
                <div class="iter-metric-value">${ma.f1_score?.toFixed(4) || '—'}</div>
            </div>
        </div>
    `;
    
    log.insertBefore(entry, log.firstChild);
}

async function updateHistoryChart() {
    try {
        const res = await fetch(`${API}/api/iterations`);
        const data = await res.json();
        
        if (historyChart && data.iterations.length > 0) {
            const f1After = data.iterations.map(it => it.metrics_after.f1_score || 0);
            const f1Before = data.iterations.map(it => it.metrics_before.f1_score || 0);
            historyChart.setData(f1After, f1Before);
        }
    } catch (err) {
        console.error('Failed to update history:', err);
    }
}


// ─── Utilities ──────────────────────────────────────

async function loadModel() {
    try {
        const res = await fetch(`${API}/api/load-model`, { method: 'POST' });
        const data = await res.json();
        if (data.success) {
            checkStatus();
        }
    } catch (err) {
        console.error('Failed to load model:', err);
    }
}

// ─── Live Defense Dashboard (Ported from React) ───

let streamInterval = null;
let isStreaming = false;
let adversarialInjection = false;
let anomalyThreshold = 0.75;
let liveTransactions = [];
let selectedLiveTx = null;
let telemetry = {
    eventsPerSec: 284,
    threatsNeutralized: 142,
    latencyMs: 8.4,
    defenseScore: 99.4
};

document.addEventListener('DOMContentLoaded', () => {
    // Setup controls
    const btnToggle = document.getElementById('btn-toggle-stream');
    if (btnToggle) {
        btnToggle.addEventListener('click', toggleStream);
    }

    const btnInject = document.getElementById('btn-inject-attack');
    if (btnInject) {
        btnInject.addEventListener('click', () => {
            adversarialInjection = !adversarialInjection;
            updateInjectBtn();
        });
    }

    const slider = document.getElementById('threshold-slider');
    if (slider) {
        slider.addEventListener('input', (e) => {
            anomalyThreshold = parseFloat(e.target.value);
            document.getElementById('threshold-display').textContent = `Threshold: ${(anomalyThreshold * 100).toFixed(0)}%`;
            updateAllBadges(); // Re-evaluate visible txs
        });
    }

    document.querySelectorAll('.model-select-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.model-select-btn').forEach(b => {
                b.className = 'model-select-btn p-2.5 rounded-xl border text-left text-xs font-mono transition-all bg-slate-950/60 border-slate-800 text-slate-400 hover:border-slate-700';
            });
            const t = e.currentTarget;
            t.className = 'model-select-btn p-2.5 rounded-xl border text-left text-xs font-mono transition-all bg-cyan-500/15 border-cyan-500 text-cyan-300 shadow-[0_0_12px_rgba(6,182,212,0.2)]';
            document.getElementById('hud-topology').textContent = t.dataset.model;
        });
    });
});

function toggleStream() {
    isStreaming = !isStreaming;
    const btn = document.getElementById('btn-toggle-stream');
    const icon = document.getElementById('stream-icon');
    const text = document.getElementById('stream-text');
    const spinner = document.getElementById('feed-spinner');

    if (isStreaming) {
        btn.className = 'flex items-center gap-2 px-3.5 py-1.5 rounded-xl text-xs font-semibold border backdrop-blur-md transition-all bg-amber-500/10 border-amber-500/30 text-amber-400 hover:bg-amber-500/20';
        text.textContent = 'Halt Stream';
        if (icon) icon.setAttribute('data-lucide', 'pause');
        if (spinner) spinner.style.animationPlayState = 'running';
        
        // Initial mock transactions if empty
        if (liveTransactions.length === 0) {
            document.getElementById('tx-feed-container').innerHTML = '';
            for(let i=0; i<4; i++) processNewTransaction(generateLiveTransaction());
        }

        streamInterval = setInterval(() => {
            processNewTransaction(generateLiveTransaction());
        }, 2200);
    } else {
        btn.className = 'flex items-center gap-2 px-3.5 py-1.5 rounded-xl text-xs font-semibold border backdrop-blur-md transition-all bg-emerald-500/10 border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/20';
        text.textContent = 'Resume Stream';
        if (icon) icon.setAttribute('data-lucide', 'play');
        if (spinner) spinner.style.animationPlayState = 'paused';
        clearInterval(streamInterval);
    }
    lucide.createIcons();
}

function updateInjectBtn() {
    const btn = document.getElementById('btn-inject-attack');
    const text = document.getElementById('inject-text');
    if (adversarialInjection) {
        btn.className = 'flex items-center gap-2 px-4 py-1.5 rounded-xl text-xs font-semibold tracking-wide border transition-all bg-rose-600 text-white border-rose-400 shadow-[0_0_20px_rgba(225,29,72,0.6)] animate-pulse';
        text.textContent = 'ADVERSARIAL LOAD INJECTED';
    } else {
        btn.className = 'flex items-center gap-2 px-4 py-1.5 rounded-xl text-xs font-semibold tracking-wide border transition-all bg-slate-900/90 border-slate-800 text-slate-300 hover:border-rose-500/50 hover:text-rose-400';
        text.textContent = 'Inject Adversarial Attack';
    }
}

function generateLiveTransaction() {
    const isAttack = adversarialInjection ? Math.random() > 0.35 : Math.random() > 0.72;
    const anomalyScore = isAttack ? +(0.72 + Math.random() * 0.26).toFixed(2) : +(0.04 + Math.random() * 0.42).toFixed(2);
    const now = new Date();
    const timeStr = `${now.toTimeString().split(" ")[0]}.${Math.floor(Math.random() * 90 + 10)}`;
    const newId = `TX-${Math.floor(1000 + Math.random() * 9000)}-${Math.random().toString(36).substring(2, 6).toUpperCase()}`;

    return {
        id: newId,
        timestamp: timeStr,
        amount: isAttack ? +(Math.random() * 2400 + 400).toFixed(2) : +(Math.random() * 120 + 8).toFixed(2),
        currency: "USD",
        user: isAttack ? `usr_threat_${Math.floor(Math.random() * 899 + 100)}` : `usr_client_${Math.floor(Math.random() * 899 + 100)}`,
        cardLast4: Math.floor(1000 + Math.random() * 9000).toString(),
        cardBrand: Math.random() > 0.5 ? "VISA" : "MASTERCARD",
        ipGeo: isAttack ? "Tor Exit / Residential Node" : "Austin, TX (US)",
        anomalyScore: anomalyScore,
        attackVector: isAttack ? (Math.random() > 0.5 ? "Adversarial Noise Perturbation" : "Sybil Mule Cluster Ring") : null,
        features: isAttack
            ? [
                { name: "Latent Feature Distortion", impact: 0.48, description: "Perturbation delta in high-dimensional embedding" },
                { name: "Graph Node Centrality", impact: 0.36, description: "Direct edge to known fraud syndicate wallet" },
                { name: "Sub-millisecond Timing Jitter", impact: 0.16, description: "Automated API script signature" }
              ]
            : [
                { name: "Biometric Hardware Token", impact: -0.42, description: "FIDO2 signature verified" },
                { name: "Historical Spend Vector", impact: -0.29, description: "Conforms to user baseline behavior" },
                { name: "Device Reputation Score", impact: -0.19, description: "Clean telemetry over 180 days" }
              ]
    };
}

function processNewTransaction(tx) {
    liveTransactions.unshift(tx);
    if (liveTransactions.length > 15) liveTransactions.pop();
    
    // Update Telemetry
    telemetry.eventsPerSec = Math.floor(270 + Math.random() * 30);
    if (tx.anomalyScore >= anomalyThreshold) telemetry.threatsNeutralized++;
    telemetry.latencyMs = +(7.5 + Math.random() * 2.2).toFixed(1);
    telemetry.defenseScore = +(99.1 + Math.random() * 0.7).toFixed(2);
    
    document.getElementById('hud-eps').textContent = telemetry.eventsPerSec;
    document.getElementById('hud-threats').textContent = telemetry.threatsNeutralized;
    document.getElementById('live-latency').textContent = `${telemetry.latencyMs}ms`;
    document.getElementById('hud-score').textContent = telemetry.defenseScore;
    document.getElementById('feed-count').textContent = `${liveTransactions.length} buffered`;

    renderLiveFeed();
    if (!selectedLiveTx) selectLiveTransaction(tx.id);
}

function getBadgeConfig(score) {
    if (score >= anomalyThreshold) {
        return { label: "BLOCKED / ISOLATED", bg: "bg-rose-500/10", border: "border-rose-500/40", text: "text-rose-400", glow: "shadow-[0_0_12px_rgba(244,63,94,0.3)]" };
    }
    if (score >= anomalyThreshold * 0.75) {
        return { label: "3DS ADAPTIVE CHALLENGE", bg: "bg-amber-500/10", border: "border-amber-500/40", text: "text-amber-400", glow: "shadow-[0_0_12px_rgba(245,158,11,0.3)]" };
    }
    return { label: "SECURE & VERIFIED", bg: "bg-emerald-500/10", border: "border-emerald-500/40", text: "text-emerald-400", glow: "shadow-[0_0_12px_rgba(16,185,129,0.2)]" };
}

function renderLiveFeed() {
    const container = document.getElementById('tx-feed-container');
    container.innerHTML = liveTransactions.map(tx => {
        const badge = getBadgeConfig(tx.anomalyScore);
        const isSelected = selectedLiveTx && selectedLiveTx.id === tx.id;
        const selClass = isSelected 
            ? "bg-slate-800/90 border-cyan-500/80 shadow-[0_0_20px_rgba(6,182,212,0.15)] ring-1 ring-cyan-500/40" 
            : "bg-slate-950/70 border-slate-800/80 hover:border-slate-700 hover:bg-slate-900/60";
        const scoreClass = tx.anomalyScore >= anomalyThreshold ? "text-rose-400" : "text-emerald-400";
        
        return `
            <div onclick="selectLiveTransaction('${tx.id}')" class="p-3.5 rounded-xl border transition-all cursor-pointer relative overflow-hidden group ${selClass}" id="feed-card-${tx.id}">
                <div class="flex items-center justify-between">
                    <div class="flex items-center gap-2">
                        <i data-lucide="credit-card" class="w-4 h-4 ${isSelected ? "text-cyan-400" : "text-slate-500"}"></i>
                        <span class="font-mono text-xs font-bold text-slate-200 tracking-tight">${tx.id}</span>
                    </div>
                    <span class="text-[11px] font-mono text-slate-500">${tx.timestamp}</span>
                </div>
                <div class="flex items-end justify-between mt-3">
                    <div>
                        <div class="text-lg font-black font-mono text-white">$${tx.amount.toFixed(2)} <span class="text-xs font-normal text-slate-400 uppercase">${tx.currency}</span></div>
                        <div class="text-xs text-slate-400 font-mono flex items-center gap-1.5 mt-0.5">
                            <span class="uppercase font-semibold text-slate-300">${tx.cardBrand}</span>
                            <span>•••• ${tx.cardLast4}</span>
                        </div>
                    </div>
                    <div class="text-right">
                        <div class="text-[10px] font-mono uppercase text-slate-400">Risk Anomaly</div>
                        <div class="text-base font-black font-mono ${scoreClass}">${(tx.anomalyScore * 100).toFixed(0)}%</div>
                    </div>
                </div>
                <div class="mt-3 pt-2.5 border-t border-slate-800/60 flex items-center justify-between">
                    <span class="text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${badge.bg} ${badge.border} ${badge.text}">${badge.label}</span>
                    <span class="text-[10px] font-mono text-slate-500 truncate max-w-[140px]">${tx.ipGeo}</span>
                </div>
                ${tx.attackVector ? `
                    <div class="mt-2 text-[11px] font-mono text-rose-400 bg-rose-950/40 border border-rose-800/40 px-2.5 py-1 rounded-lg flex items-center gap-1.5">
                        <i data-lucide="alert-triangle" class="w-3.5 h-3.5 shrink-0"></i>
                        <span class="truncate">${tx.attackVector}</span>
                    </div>
                ` : ''}
            </div>
        `;
    }).join('');
    lucide.createIcons();
}

function selectLiveTransaction(id) {
    selectedLiveTx = liveTransactions.find(t => t.id === id);
    if (!selectedLiveTx) return;
    
    // Update active class in feed
    document.querySelectorAll('[id^="feed-card-"]').forEach(el => {
        el.className = "p-3.5 rounded-xl border transition-all cursor-pointer relative overflow-hidden group bg-slate-950/70 border-slate-800/80 hover:border-slate-700 hover:bg-slate-900/60";
        el.querySelector('[data-lucide="credit-card"]').classList.remove('text-cyan-400');
        el.querySelector('[data-lucide="credit-card"]').classList.add('text-slate-500');
    });
    const activeCard = document.getElementById(`feed-card-${id}`);
    if (activeCard) {
        activeCard.className = "p-3.5 rounded-xl border transition-all cursor-pointer relative overflow-hidden group bg-slate-800/90 border-cyan-500/80 shadow-[0_0_20px_rgba(6,182,212,0.15)] ring-1 ring-cyan-500/40";
        activeCard.querySelector('[data-lucide="credit-card"]').classList.remove('text-slate-500');
        activeCard.querySelector('[data-lucide="credit-card"]').classList.add('text-cyan-400');
    }

    // Update Decoder
    document.getElementById('xai-tx-id').textContent = `Analyzing Transaction ${id}`;
    document.getElementById('xai-card-brand').textContent = `${selectedLiveTx.cardBrand} • TOKENIZED SECURE SHIELD`;
    document.getElementById('xai-card-num').textContent = `•••• •••• •••• ${selectedLiveTx.cardLast4}`;
    document.getElementById('xai-holder').textContent = `HOLDER: ${selectedLiveTx.user}`;
    document.getElementById('xai-amount').textContent = `$${selectedLiveTx.amount.toFixed(2)}`;
    document.getElementById('xai-confidence').textContent = `AI CONFIDENCE: ${(99 + Math.random()).toFixed(1)}%`;
    
    const badge = getBadgeConfig(selectedLiveTx.anomalyScore);
    const badgeEl = document.getElementById('xai-badge');
    badgeEl.className = `px-3 py-1.5 rounded-xl border text-xs font-mono font-bold tracking-wider ${badge.bg} ${badge.border} ${badge.text} ${badge.glow}`;
    badgeEl.textContent = badge.label;
    badgeEl.classList.remove('hidden');

    // Update SHAP Bars
    const shapContainer = document.getElementById('shap-bars-container');
    shapContainer.innerHTML = selectedLiveTx.features.map(feat => {
        const isRisk = feat.impact > 0;
        const percentage = Math.min(Math.abs(feat.impact) * 160, 100);
        return `
            <div class="p-3 rounded-xl bg-slate-950/70 border border-slate-800/80">
                <div class="flex items-center justify-between text-xs">
                    <span class="font-semibold text-slate-200">${feat.name}</span>
                    <span class="font-mono font-bold ${isRisk ? "text-rose-400" : "text-emerald-400"}">
                        ${isRisk ? '+' : ''}${feat.impact.toFixed(2)}
                    </span>
                </div>
                <p class="text-[11px] text-slate-400 mt-1">${feat.description}</p>
                <div class="w-full bg-slate-800/80 h-1.5 rounded-full overflow-hidden mt-2 flex">
                    ${!isRisk ? `<div class="bg-emerald-500 h-full rounded-full transition-all duration-700 shadow-[0_0_8px_rgba(16,185,129,0.5)]" style="width: ${percentage}%"></div>` : ''}
                    ${isRisk ? `<div class="bg-rose-500 h-full rounded-full transition-all duration-700 ml-auto shadow-[0_0_8px_rgba(244,63,94,0.5)]" style="width: ${percentage}%"></div>` : ''}
                </div>
            </div>
        `;
    }).join('');
}

function updateAllBadges() {
    renderLiveFeed();
    if (selectedLiveTx) selectLiveTransaction(selectedLiveTx.id);
}
