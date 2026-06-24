// ===== CONFIG =====
const API_URL = 'http://localhost:8000';

// ===== STATE =====
let allTickets = [];

// ===== NAVIGATION =====
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
        e.preventDefault();
        const page = item.dataset.page;
        
        // Update nav
        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        item.classList.add('active');
        
        // Update page
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.getElementById(page + 'Page').classList.add('active');
        
        // Load data if needed
        if (page === 'tickets') loadTickets();
        if (page === 'analytics') loadAnalytics();
    });
});

// ===== CHARACTER COUNT =====
document.getElementById('ticketText').addEventListener('input', function() {
    document.getElementById('charCount').textContent = this.value.length + ' characters';
});

// ===== CLASSIFY TICKET =====
async function classifyTicket() {
    const text = document.getElementById('ticketText').value.trim();
    const customerId = document.getElementById('customerId').value.trim();
    const customerEmail = document.getElementById('customerEmail').value.trim();
    
    if (!text || text.length < 5) {
        alert('Please enter a ticket description (at least 5 characters)');
        return;
    }
    
    // Show loading
    document.getElementById('loadingOverlay').classList.add('active');
    
    try {
        const response = await fetch(`${API_URL}/classify`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: text,
                customer_id: customerId || null,
                customer_email: customerEmail || null
            })
        });
        
        if (!response.ok) throw new Error('Classification failed');
        
        const result = await response.json();
        
        // Display result
        displayResult(result);
        
        // Update ticket count
        updateTicketCount();
        
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to classify ticket. Is the backend running?');
    } finally {
        document.getElementById('loadingOverlay').classList.remove('active');
    }
}

function displayResult(result) {
    const resultCard = document.getElementById('resultCard');
    
    // Category
    document.getElementById('categoryTag').textContent = result.category;
    document.getElementById('categoryTag').className = 'tag';
    document.getElementById('categoryConfidence').textContent = result.category_confidence + '%';
    
    // Priority
    const priorityTag = document.getElementById('priorityTag');
    priorityTag.textContent = result.priority;
    priorityTag.className = 'tag priority-' + result.priority.toLowerCase();
    document.getElementById('priorityConfidence').textContent = result.priority_confidence + '%';
    
    // Category probabilities
    const catBars = document.getElementById('categoryBars');
    catBars.innerHTML = '';
    Object.entries(result.all_categories)
        .sort((a, b) => b[1] - a[1])
        .forEach(([label, value]) => {
            catBars.innerHTML += createProbBar(label, value, 'category');
        });
    
    // Priority probabilities
    const priBars = document.getElementById('priorityBars');
    priBars.innerHTML = '';
    Object.entries(result.all_priorities)
        .sort((a, b) => b[1] - a[1])
        .forEach(([label, value]) => {
            priBars.innerHTML += createProbBar(label, value, 'priority');
        });
    
    resultCard.style.display = 'block';
    resultCard.scrollIntoView({ behavior: 'smooth' });
}

function createProbBar(label, value, type) {
    const color = type === 'priority' 
        ? (label === 'High' ? '#ef4444' : label === 'Medium' ? '#f59e0b' : '#10b981')
        : '#6366f1';
    
    return `
        <div class="prob-bar">
            <span class="prob-label">${label}</span>
            <div class="prob-track">
                <div class="prob-fill" style="width: ${value}%; background: ${color}"></div>
            </div>
            <span class="prob-value">${value}%</span>
        </div>
    `;
}

function clearResult() {
    document.getElementById('ticketText').value = '';
    document.getElementById('customerId').value = '';
    document.getElementById('customerEmail').value = '';
    document.getElementById('charCount').textContent = '0 characters';
    document.getElementById('resultCard').style.display = 'none';
    document.getElementById('ticketText').focus();
}

// ===== TICKETS PAGE =====
async function loadTickets() {
    try {
        const response = await fetch(`${API_URL}/tickets`);
        if (!response.ok) throw new Error('Failed to load tickets');
        
        allTickets = await response.json();
        renderTickets(allTickets);
        updateTicketCount();
        
    } catch (error) {
        console.error('Error:', error);
    }
}

function renderTickets(tickets) {
    const tbody = document.getElementById('ticketsBody');
    
    if (tickets.length === 0) {
        tbody.innerHTML = '<tr class="empty-row"><td colspan="7">No tickets classified yet. Go to Classify to start.</td></tr>';
        return;
    }
    
    tbody.innerHTML = tickets.map(ticket => `
        <tr>
            <td>#${ticket.id}</td>
            <td class="ticket-text" title="${ticket.text}">${ticket.text}</td>
            <td>
                <span class="category-badge ${ticket.category.toLowerCase().replace(' ', '-')}">
                    ${ticket.category}
                </span>
            </td>
            <td>
                <span class="priority-badge ${ticket.priority.toLowerCase()}">
                    <i class="fas fa-circle" style="font-size: 6px"></i>
                    ${ticket.priority}
                </span>
            </td>
            <td>${Math.round((ticket.category_confidence + ticket.priority_confidence) / 2)}%</td>
            <td>${new Date(ticket.timestamp).toLocaleString()}</td>
            <td><span class="status-badge">${ticket.status}</span></td>
        </tr>
    `).join('');
}

function filterTickets() {
    const catFilter = document.getElementById('filterCategory').value;
    const priFilter = document.getElementById('filterPriority').value;
    
    let filtered = allTickets;
    
    if (catFilter) {
        filtered = filtered.filter(t => t.category === catFilter);
    }
    if (priFilter) {
        filtered = filtered.filter(t => t.priority === priFilter);
    }
    
    renderTickets(filtered);
}

function updateTicketCount() {
    document.getElementById('ticketCount').textContent = allTickets.length;
}

// ===== ANALYTICS PAGE =====
async function loadAnalytics() {
    try {
        const response = await fetch(`${API_URL}/stats`);
        if (!response.ok) throw new Error('Failed to load stats');
        
        const stats = await response.json();
        
        // Update stat cards
        document.getElementById('statTotal').textContent = stats.total_tickets;
        document.getElementById('statConfidence').textContent = stats.avg_confidence + '%';
        document.getElementById('statHigh').textContent = (stats.priorities.High || 0);
        document.getElementById('statResolved').textContent = stats.total_tickets;
        
        // Category chart
        const catChart = document.getElementById('categoryChart');
        const maxCat = Math.max(...Object.values(stats.categories), 1);
        catChart.innerHTML = Object.entries(stats.categories)
            .sort((a, b) => b[1] - a[1])
            .map(([label, value]) => {
                const className = 'category-' + label.toLowerCase().replace(' ', '-');
                const width = (value / maxCat * 100);
                return `
                    <div class="chart-bar-item">
                        <span class="chart-label">${label}</span>
                        <div class="chart-track">
                            <div class="chart-fill ${className}" style="width: ${width}%">
                                ${value}
                            </div>
                        </div>
                    </div>
                `;
            }).join('');
        
        // Priority chart
        const priChart = document.getElementById('priorityChart');
        const maxPri = Math.max(...Object.values(stats.priorities), 1);
        const priorityOrder = ['High', 'Medium', 'Low'];
        priChart.innerHTML = priorityOrder
            .filter(p => stats.priorities[p])
            .map(p => {
                const value = stats.priorities[p];
                const width = (value / maxPri * 100);
                return `
                    <div class="chart-bar-item">
                        <span class="chart-label">${p}</span>
                        <div class="chart-track">
                            <div class="chart-fill priority-${p.toLowerCase()}" style="width: ${width}%">
                                ${value}
                            </div>
                        </div>
                    </div>
                `;
            }).join('');
        
    } catch (error) {
        console.error('Error:', error);
    }
}

// ===== HEALTH CHECK =====
async function checkHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        
        const dot = document.querySelector('.status-dot');
        if (data.status === 'healthy') {
            dot.classList.add('online');
        } else {
            dot.classList.remove('online');
        }
    } catch (error) {
        document.querySelector('.status-dot').classList.remove('online');
    }
}

// Check health every 5 seconds
setInterval(checkHealth, 5000);
checkHealth();

// Load initial data
loadTickets();