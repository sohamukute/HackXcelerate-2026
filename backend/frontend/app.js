// Cognitive Scheduler - Frontend JavaScript

const API_BASE = '/api';

// DOM Elements
const generateBtn = document.getElementById('generateBtn');
const currentTaskInput = document.getElementById('currentTask');
const previousTaskInput = document.getElementById('previousTask');
const useGeminiCheckbox = document.getElementById('useGemini');
const resultsSection = document.getElementById('resultsSection');
const loadingState = document.getElementById('loadingState');
const errorState = document.getElementById('errorState');

// Event Listeners
generateBtn.addEventListener('click', generateSchedule);

// Main Function
async function generateSchedule() {
    const currentTask = currentTaskInput.value.trim();
    const previousTask = previousTaskInput.value.trim();

    if (!currentTask || !previousTask) {
        showError('Please fill in both task fields');
        return;
    }

    // Show loading
    resultsSection.style.display = 'none';
    errorState.style.display = 'none';
    loadingState.style.display = 'block';

    try {
        const response = await fetch(`${API_BASE}/schedules/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                current_task_text: currentTask,
                previous_task_text: previousTask,
                use_gemini: useGeminiCheckbox.checked,
                weekly_routine: {
                    monday: [],
                    tuesday: [],
                    wednesday: [],
                    thursday: [],
                    friday: [],
                    saturday: [],
                    sunday: []
                }
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayResults(data);

    } catch (error) {
        showError(`Failed to generate schedule: ${error.message}`);
    } finally {
        loadingState.style.display = 'none';
    }
}

// Display Results
function displayResults(data) {
    // Show results section
    resultsSection.style.display = 'block';

    // Cognitive Analysis
    const fatigueScore = data.tlx_analysis.fatigue_score;
    const energyState = data.tlx_analysis.energy_state;

    document.getElementById('fatigueScore').textContent = `${fatigueScore}/100`;

    const energyBadge = document.getElementById('energyState');
    energyBadge.textContent = energyState;
    energyBadge.className = 'metric-value energy-badge ' + energyState.toLowerCase();

    // Task Analysis
    document.getElementById('currentTaskTitle').textContent = data.current_task.title;
    document.getElementById('currentDifficulty').textContent = data.current_task.inferred_difficulty;
    document.getElementById('currentDifficulty').className = 'badge ' + data.current_task.inferred_difficulty.toLowerCase();
    document.getElementById('currentLoad').textContent = data.current_task.cognitive_load_score.toFixed(2);

    document.getElementById('previousTaskTitle').textContent = data.previous_task.title;
    document.getElementById('previousDifficulty').textContent = data.previous_task.inferred_difficulty;
    document.getElementById('previousDifficulty').className = 'badge ' + data.previous_task.inferred_difficulty.toLowerCase();
    document.getElementById('previousLoad').textContent = data.previous_task.cognitive_load_score.toFixed(2);

    // Timetable
    const timetable = document.getElementById('timetable');
    timetable.innerHTML = '';

    let totalWork = 0;
    let totalBreak = 0;

    data.generated_timetable.forEach((entry, index) => {
        const entryDiv = document.createElement('div');
        entryDiv.className = 'timetable-entry ' + entry.type.toLowerCase().replace(' ', '-');

        // Calculate duration
        const [startH, startM] = entry.start_time.split(':').map(Number);
        const [endH, endM] = entry.end_time.split(':').map(Number);
        const duration = (endH * 60 + endM) - (startH * 60 + startM);

        // Track time
        if (entry.type === 'Break') {
            totalBreak += duration;
        } else if (entry.type !== 'Fixed') {
            totalWork += duration;
        }

        // Icon
        const icon = {
            'Deep Work': '🧠',
            'Light Work': '📝',
            'Break': '☕',
            'Fixed': '📌'
        }[entry.type] || '•';

        entryDiv.innerHTML = `
            <div class="entry-time">${entry.start_time} - ${entry.end_time}</div>
            <div class="entry-title">${icon} ${entry.title}</div>
            <div class="entry-badge">${entry.cognitive_intensity}</div>
        `;

        timetable.appendChild(entryDiv);
    });

    // Stats
    document.getElementById('workTime').textContent = `${(totalWork / 60).toFixed(1)}h`;
    document.getElementById('breakTime').textContent = `${(totalBreak / 60).toFixed(1)}h`;
    document.getElementById('totalEntries').textContent = data.generated_timetable.length;

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Show Error
function showError(message) {
    errorState.style.display = 'block';
    document.getElementById('errorMessage').textContent = message;

    setTimeout(() => {
        errorState.style.display = 'none';
    }, 5000);
}

// Sample Data Button (for testing)
function loadSampleData() {
    currentTaskInput.value = 'Solve advanced graph theory problems and implement Dijkstra and Floyd Warshall algorithms';
    previousTaskInput.value = 'Solved 3 hours of competitive programming dynamic programming questions';
}

// Add sample button if needed
if (window.location.search.includes('demo')) {
    loadSampleData();
}
