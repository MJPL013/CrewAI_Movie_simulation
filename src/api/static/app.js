const API_BASE = '/api';
let currentJobId = null;
let pollInterval = null;

// DOM Elements
const sceneForm = document.getElementById('scene-form');
const inputSection = document.getElementById('input-section');
const statusSection = document.getElementById('status-section');
const resultsSection = document.getElementById('results-section');
const generateBtn = document.getElementById('generate-btn');
const newGenerationBtn = document.getElementById('new-generation-btn');

// Event Listeners
sceneForm.addEventListener('submit', handleSubmit);
newGenerationBtn.addEventListener('click', resetForm);

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
        const tabName = e.target.dataset.tab;
        switchTab(tabName);
    });
});

async function handleSubmit(e) {
    e.preventDefault();
    
    const prompt = document.getElementById('creative-prompt').value;
    const maxIterations = parseInt(document.getElementById('max-iterations').value);
    const llmProvider = document.getElementById('llm-provider').value;
    
    // Disable form
    generateBtn.disabled = true;
    generateBtn.textContent = 'Generating...';
    
    try {
        // Create job
        const response = await fetch(`${API_BASE}/previs/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                creative_prompt: prompt,
                max_iterations: maxIterations,
                llm_provider: llmProvider
            })
        });
        
        const data = await response.json();
        currentJobId = data.job_id;
        
        // Show status section
        inputSection.classList.add('hidden');
        statusSection.classList.remove('hidden');
        
        document.getElementById('job-id-display').textContent = currentJobId;
        document.getElementById('max-iteration-display').textContent = maxIterations;
        
        // Start polling
        startPolling();
        
    } catch (error) {
        alert('Error creating job: ' + error.message);
        generateBtn.disabled = false;
        generateBtn.textContent = 'Generate Storyboard';
    }
}

function startPolling() {
    pollInterval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE}/previs/status/${currentJobId}`);
            const status = await response.json();
            
            updateStatus(status);
            
            if (status.status === 'completed' || status.status === 'failed') {
                clearInterval(pollInterval);
                
                if (status.status === 'completed') {
                    await loadResults();
                } else {
                    alert('Job failed: ' + status.error);
                    resetForm();
                }
            }
        } catch (error) {
            console.error('Polling error:', error);
        }
    }, 2000); // Poll every 2 seconds
}

function updateStatus(status) {
    // Update badge
    const badge = document.getElementById('status-badge');
    badge.textContent = status.status.charAt(0).toUpperCase() + status.status.slice(1);
    badge.className = `status-badge ${status.status}`;
    
    // Update iteration
    document.getElementById('current-iteration').textContent = status.current_iteration;
    
    // Update progress bar
    const progress = (status.current_iteration / status.max_iterations) * 100;
    document.getElementById('progress-fill').style.width = `${progress}%`;
    
    // Update iterations list
    const iterationsList = document.getElementById('iterations-list');
    iterationsList.innerHTML = '';
    
    status.iterations.forEach(iter => {
        const iterDiv = document.createElement('div');
        iterDiv.className = 'iteration-item';
        iterDiv.innerHTML = `
            <h4>Iteration ${iter.iteration}</h4>
            <div class="iteration-scores">
                <div class="score">
                    <span>Creative:</span>
                    <span class="score-value">${iter.creative_score || 'N/A'}/10</span>
                    <span>${iter.creative_approved ? '✓' : '✗'}</span>
                </div>
                <div class="score">
                    <span>Technical:</span>
                    <span class="score-value">${iter.technical_score || 'N/A'}/10</span>
                    <span>${iter.technical_approved ? '✓' : '✗'}</span>
                </div>
            </div>
        `;
        iterationsList.appendChild(iterDiv);
    });
}

async function loadResults() {
    try {
        const response = await fetch(`${API_BASE}/previs/result/${currentJobId}`);
        const result = await response.json();
        
        // Hide status, show results
        statusSection.classList.add('hidden');
        resultsSection.classList.remove('hidden');
        
        // Update summary
        document.getElementById('total-shots').textContent = result.storyboard.length;
        document.getElementById('final-iterations').textContent = result.total_iterations;
        document.getElementById('creative-score').textContent = 
            result.final_creative_score ? `${result.final_creative_score}/10` : 'N/A';
        document.getElementById('technical-score').textContent = 
            result.final_technical_score ? `${result.final_technical_score}/10` : 'N/A';
        
        // Display creative brief
        document.getElementById('creative-brief-display').textContent = result.creative_brief;
        
        // Display storyboard shots
        const shotsContainer = document.getElementById('shots-container');
        shotsContainer.innerHTML = '';
        
        result.storyboard.forEach(shot => {
            const shotCard = document.createElement('div');
            shotCard.className = 'shot-card';
            shotCard.innerHTML = `
                <div class="shot-header">
                    <span class="shot-number">Shot ${shot.shot_number}</span>
                    <span class="shot-type">${shot.shot_type}</span>
                </div>
                <div class="shot-details">
                    <div class="shot-detail">
                        <strong>Framing:</strong>
                        <span>${shot.framing_description}</span>
                    </div>
                    <div class="shot-detail">
                        <strong>Action:</strong>
                        <span>${shot.action_description}</span>
                    </div>
                    <div class="shot-detail">
                        <strong>Camera Movement:</strong>
                        <span>${shot.camera_movement}</span>
                    </div>
                    <div class="shot-detail">
                        <strong>Duration:</strong>
                        <span>${shot.duration_seconds} seconds</span>
                    </div>
                    <div class="shot-detail">
                        <strong>Visual Notes:</strong>
                        <span>${shot.visual_notes}</span>
                    </div>
                </div>
            `;
            shotsContainer.appendChild(shotCard);
        });
        
    } catch (error) {
        alert('Error loading results: ' + error.message);
    }
}

function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    
    // Update content
    document.querySelectorAll('.tab-pane').forEach(pane => {
        pane.classList.remove('active');
    });
    document.getElementById(`${tabName}-content`).classList.add('active');
}

function resetForm() {
    // Clear form
    document.getElementById('creative-prompt').value = '';
    generateBtn.disabled = false;
    generateBtn.textContent = 'Generate Storyboard';
    
    // Reset sections
    resultsSection.classList.add('hidden');
    statusSection.classList.add('hidden');
    inputSection.classList.remove('hidden');
    
    // Clear job
    currentJobId = null;
    if (pollInterval) {
        clearInterval(pollInterval);
    }
}