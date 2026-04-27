document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('recommendation-form');
    const loader = document.getElementById('loader');
    const resultsContainer = document.getElementById('results-container');
    const cardsGrid = document.getElementById('cards-grid');
    const resultsMeta = document.getElementById('results-meta');

    // Remove old error messages
    const clearError = () => {
        const existingError = document.querySelector('.error-message');
        if (existingError) existingError.remove();
    };

    const showError = (message) => {
        clearError();
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.textContent = message;
        form.parentElement.insertBefore(errorDiv, form);
    };

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        clearError();
        
        const condition = document.getElementById('condition').value.trim();
        const allergy = document.getElementById('allergy').value.trim();

        if (!condition || !allergy) {
            showError("Please enter both a condition and an allergy.");
            return;
        }

        // UI State
        resultsContainer.classList.add('hidden');
        loader.classList.remove('hidden');
        
        try {
            // Depending on environment, use relative or absolute path
            // In dev it might be localhost:5000/api/recommend, in prod it's just /api/recommend
            const apiUrl = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
                ? 'http://127.0.0.1:5000/api/recommend' 
                : '/api/recommend';

            const response = await fetch(apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ condition, allergy })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "An error occurred fetching recommendations.");
            }

            renderResults(data);
        } catch (error) {
            showError(error.message);
        } finally {
            loader.classList.add('hidden');
        }
    });

    function initViewer(element, sdfData, isAllergy = false) {
        if (!sdfData) return;
        
        let config = { backgroundColor: 'transparent' };
        let viewer = $3Dmol.createViewer(element, config);
        
        viewer.addModel(sdfData, "sdf");
        
        // Style: Danger (Red) for allergy, Primary (Purple/Blue) for safe drugs
        const colorScheme = isAllergy ? 'redCarbon' : 'cyanCarbon';
        
        viewer.setStyle({}, { 
            stick: { colorscheme: colorScheme, radius: 0.15 }, 
            sphere: { scale: 0.25, colorscheme: colorScheme } 
        });
        
        viewer.zoomTo();
        viewer.spin("y", 0.5); // Add dynamic rotation
        viewer.render();
        
        return viewer;
    }

    function renderResults(data) {
        cardsGrid.innerHTML = '';
        
        // Render Allergy 3D Preview if available
        const allergyPreview = document.getElementById('allergy-preview');
        const allergyNameDisplay = document.getElementById('allergy-name-display');
        const allergyViewerDiv = document.getElementById('allergy-viewer');
        
        if (data.allergy_sdf) {
            allergyNameDisplay.textContent = data.allergy;
            allergyPreview.classList.remove('hidden');
            allergyViewerDiv.innerHTML = ''; // clear previous
            initViewer(allergyViewerDiv, data.allergy_sdf, true);
        } else {
            allergyPreview.classList.add('hidden');
        }
        
        if (!data.results || data.results.length === 0) {
            resultsMeta.textContent = `No safe alternatives found for ${data.condition} given a ${data.allergy} allergy.`;
            resultsContainer.classList.remove('hidden');
            return;
        }

        resultsMeta.innerHTML = `Found <strong>${data.results.length}</strong> safe alternatives for <strong>${data.condition}</strong> (excluding cross-reactivity with <strong>${data.allergy}</strong>).`;

        data.results.forEach((drug, index) => {
            const card = document.createElement('div');
            card.className = 'result-card';
            card.style.animationDelay = `${index * 0.1}s`;
            card.style.animation = 'fadeInUp 0.5s ease-out forwards';
            card.style.opacity = '0';

            // Calculate percentage for CSS conic gradient
            const scorePercent = Math.round(drug.score * 100);
            const sentimentClass = drug.sentiment > 0 ? 'high-sentiment' : (drug.sentiment < -0.1 ? 'low-sentiment' : '');
            
            // Unique ID for the viewer container
            const viewerId = `viewer-${index}`;
            
            card.innerHTML = `
                <div class="card-content-wrapper">
                    <div class="card-top">
                        <div class="drug-info">
                            <h3>${drug.drug}</h3>
                            <div class="metrics">
                                <span class="metric-badge">
                                    ⭐ ${drug.rating}/10 Rating
                                </span>
                                <span class="metric-badge ${sentimentClass}">
                                    💬 ${(drug.sentiment > 0 ? '+' : '')}${drug.sentiment.toFixed(2)} Sentiment
                                </span>
                            </div>
                        </div>
                        <div class="score-circle" style="--score: ${scorePercent}">
                            <span class="score-value">${scorePercent}</span>
                            <span class="score-label">Score</span>
                        </div>
                    </div>
                    ${drug.sdf ? `<div id="${viewerId}" class="mol-viewer card-viewer"></div>` : ''}
                </div>
            `;
            
            cardsGrid.appendChild(card);
            
            // Initialize viewer for this card if SDF is present
            if (drug.sdf) {
                const viewerElement = document.getElementById(viewerId);
                initViewer(viewerElement, drug.sdf, false);
            }
        });

        resultsContainer.classList.remove('hidden');
    }
});
