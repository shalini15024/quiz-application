// global state
let sessionId = null;
let currentView = 'home';

// utility functions
function showView(viewName) {
    // hide all views
    document.querySelectorAll('.view').forEach(view => {
        view.classList.remove('active');
    });
    
    // show selected view
    const view = document.getElementById(`${viewName}-view`);
    if (view) {
        view.classList.add('active');
        currentView = viewName;
    }
    
    // load data for specific views
    if (viewName === 'leaderboard') {
        loadLeaderboard();
    } else if (viewName === 'stats') {
        loadStats();
    }
}

function showNotification(message, type = 'info') {
    // simple notification system
    console.log(`[${type.toUpperCase()}] ${message}`);
}

// api functions
async function apiCall(endpoint, method = 'GET', body = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    if (body) {
        options.body = JSON.stringify(body);
    }
    
    try {
        const response = await fetch(endpoint, options);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('API Error:', error);
        showNotification('Network error. Please try again.', 'error');
        return null;
    }
}

// quiz functions
async function startQuiz(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value.trim();
    const numQuestions = parseInt(document.getElementById('num-questions').value);
    
    if (!username) {
        showNotification('Please enter your name', 'error');
        return;
    }
    
    const result = await apiCall('/api/start', 'POST', {
        username: username,
        num_questions: numQuestions
    });
    
    if (result && result.success) {
        sessionId = result.session_id;
        showView('quiz');
        loadNextQuestion();
    } else {
        showNotification('Failed to start quiz. Please try again.', 'error');
    }
}

async function loadNextQuestion() {
    if (!sessionId) return;
    
    // hide feedback
    const feedback = document.getElementById('feedback');
    feedback.classList.add('hidden');
    
    // reset form
    const form = document.getElementById('answer-form');
    form.style.display = 'block';
    document.getElementById('answer-input').value = '';
    document.getElementById('answer-input').focus();
    
    const result = await apiCall(`/api/question/${sessionId}`, 'GET');
    
    if (result && result.success) {
        // update question display
        document.getElementById('question-text').textContent = result.question.question;
        document.getElementById('topic-badge').textContent = result.question.topic;
        document.getElementById('question-counter').textContent = 
            `Question ${result.question.number} of ${result.question.total}`;
        document.getElementById('skill-level').textContent = `Skill: ${result.skill_level}`;
        
        // update progress bar
        const progress = (result.question.number / result.question.total) * 100;
        document.getElementById('progress-bar').style.width = `${progress}%`;
    } else if (result && result.completed) {
        // quiz is complete
        loadSummary();
    } else {
        showNotification('Failed to load question', 'error');
    }
}

async function submitAnswer(event) {
    event.preventDefault();
    
    if (!sessionId) return;
    
    const answer = document.getElementById('answer-input').value.trim();
    
    if (!answer) {
        showNotification('Please enter an answer', 'error');
        return;
    }
    
    const result = await apiCall(`/api/answer/${sessionId}`, 'POST', {
        answer: answer
    });
    
    if (result && result.success) {
        // hide form
        const form = document.getElementById('answer-form');
        form.style.display = 'none';
        
        // show feedback
        const feedback = document.getElementById('feedback');
        feedback.classList.remove('hidden');
        
        if (result.correct) {
            feedback.classList.add('correct');
            feedback.classList.remove('incorrect');
            document.getElementById('feedback-icon').textContent = '✓';
            document.getElementById('feedback-text').textContent = 'Correct! Great job!';
        } else {
            feedback.classList.remove('correct');
            feedback.classList.add('incorrect');
            document.getElementById('feedback-icon').textContent = '✗';
            document.getElementById('feedback-text').textContent = 
                `Incorrect. The correct answer is: ${result.correct_answer}`;
        }
        
        // update skill level
        document.getElementById('skill-level').textContent = `Skill: ${result.skill_level}`;
        
        // if quiz is complete, show summary button instead of next
        if (result.completed) {
            const nextBtn = feedback.querySelector('.btn');
            nextBtn.textContent = 'View Results';
            nextBtn.onclick = loadSummary;
        }
    } else {
        showNotification('Failed to submit answer', 'error');
    }
}

function nextQuestion() {
    loadNextQuestion();
}

async function loadSummary() {
    if (!sessionId) return;
    
    const result = await apiCall(`/api/summary/${sessionId}`, 'GET');
    
    if (result && result.success) {
        showView('summary');
        
        // update username
        document.getElementById('username-display').textContent = result.username;
        
        // update score
        const scorePercentage = result.score.percentage;
        document.getElementById('score-percentage').textContent = `${scorePercentage}%`;
        document.getElementById('score-fraction').textContent = 
            `${result.score.correct}/${result.score.total}`;
        
        // animate score circle
        const circumference = 2 * Math.PI * 90;
        const offset = circumference - (scorePercentage / 100) * circumference;
        document.getElementById('score-circle').style.strokeDashoffset = offset;
        
        // update stats
        document.getElementById('avg-skill').textContent = result.avg_skill_level;
        document.getElementById('final-skill').textContent = result.final_skill_level;
        
        // display topic performance
        const topicPerf = document.getElementById('topic-performance');
        topicPerf.innerHTML = '<h3 style="margin-bottom: 1rem;">Topic Performance</h3>';
        
        for (const [topic, stats] of Object.entries(result.topic_performance)) {
            const percentage = (stats.correct / stats.total * 100).toFixed(0);
            const item = document.createElement('div');
            item.className = 'topic-item';
            item.innerHTML = `
                <span class="topic-name">${topic}</span>
                <span class="topic-score">${stats.correct}/${stats.total} (${percentage}%)</span>
            `;
            topicPerf.appendChild(item);
        }
        
        // reset session
        sessionId = null;
    } else {
        showNotification('Failed to load summary', 'error');
    }
}

async function loadLeaderboard() {
    const content = document.getElementById('leaderboard-content');
    content.innerHTML = '<div class="loading">Loading leaderboard...</div>';
    
    const result = await apiCall('/api/leaderboard', 'GET');
    
    if (result && result.success) {
        if (result.leaderboard.length === 0) {
            content.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No data available yet. Be the first to take the quiz!</p>';
            return;
        }
        
        let html = '<div class="leaderboard-table">';
        
        result.leaderboard.forEach((user, index) => {
            const rank = index + 1;
            let rankClass = '';
            if (rank === 1) rankClass = 'gold';
            else if (rank === 2) rankClass = 'silver';
            else if (rank === 3) rankClass = 'bronze';
            
            html += `
                <div class="leaderboard-row">
                    <div class="rank ${rankClass}">${rank}</div>
                    <div class="username">${user.username}</div>
                    <div class="stat">${user.accuracy}%</div>
                    <div class="stat">${user.correct_answers}/${user.total_questions}</div>
                    <div class="stat">Skill ${user.avg_skill}</div>
                </div>
            `;
        });
        
        html += '</div>';
        content.innerHTML = html;
    } else {
        content.innerHTML = '<p style="text-align: center; color: var(--error);">Failed to load leaderboard</p>';
    }
}

async function loadStats() {
    const content = document.getElementById('stats-content');
    content.innerHTML = '<div class="loading">Loading statistics...</div>';
    
    const result = await apiCall('/api/stats', 'GET');
    
    if (result && result.success) {
        const stats = result.stats;
        
        const html = `
            <div class="stats-grid-large">
                <div class="stat-card">
                    <div class="stat-card-value">${stats.total_questions}</div>
                    <div class="stat-card-label">Total Questions</div>
                </div>
                <div class="stat-card">
                    <div class="stat-card-value">${stats.total_users}</div>
                    <div class="stat-card-label">Total Users</div>
                </div>
                <div class="stat-card">
                    <div class="stat-card-value">${stats.total_attempts}</div>
                    <div class="stat-card-label">Quiz Attempts</div>
                </div>
                <div class="stat-card">
                    <div class="stat-card-value">${stats.avg_accuracy}%</div>
                    <div class="stat-card-label">Average Accuracy</div>
                </div>
            </div>
        `;
        
        content.innerHTML = html;
    } else {
        content.innerHTML = '<p style="text-align: center; color: var(--error);">Failed to load statistics</p>';
    }
}

// initialize app
document.addEventListener('DOMContentLoaded', () => {
    console.log('AI Adaptive Quiz System initialized');
    showView('home');
});
