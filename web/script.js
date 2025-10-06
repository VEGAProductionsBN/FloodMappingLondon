/**
 * UK Flood Risk Prediction System - Enhanced JavaScript
 * Handles form interactions, API calls, and dynamic content
 */

// Global configuration
const CONFIG = {
    apiEndpoint: '../backend/predict.php',
    defaultTimeout: 10000,
    animationDuration: 300
};

// Utility functions
const Utils = {
    // Format numbers with appropriate units
    formatNumber: (value, decimals = 1) => {
        return parseFloat(value).toFixed(decimals);
    },
    
    // Format large numbers with commas
    formatLargeNumber: (value) => {
        return parseInt(value).toLocaleString();
    },
    
    // Validate form data
    validateFormData: (data) => {
        const errors = [];
        
        if (!data.regionName || data.regionName.trim() === '') {
            errors.push('Region name is required');
        }
        
        if (!data.populationDensity || data.populationDensity <= 0) {
            errors.push('Population density must be greater than 0');
        }
        
        if (!data.avgElevation || data.avgElevation < 0) {
            errors.push('Average elevation must be non-negative');
        }
        
        if (!data.areaKm2 || data.areaKm2 <= 0) {
            errors.push('Area must be greater than 0');
        }
        
        if (!data.riverDensity || data.riverDensity < 0) {
            errors.push('River density must be non-negative');
        }
        
        if (!data.avgRainfall || data.avgRainfall < 0) {
            errors.push('Average rainfall must be non-negative');
        }
        
        if (!data.maxRainfall || data.maxRainfall < 0) {
            errors.push('Maximum rainfall must be non-negative');
        }
        
        if (!data.avgFlow || data.avgFlow < 0) {
            errors.push('Average flow must be non-negative');
        }
        
        if (!data.maxLevel || data.maxLevel < 0) {
            errors.push('Maximum level must be non-negative');
        }
        
        return errors;
    },
    
    // Show error message
    showError: (message) => {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.style.cssText = `
            background: #e74c3c;
            color: White;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            text-align: center;
            animation: fadeIn 0.3s ease-in;
        `;
        errorDiv.textContent = message;
        
        const form = document.getElementById('floodForm');
        form.insertBefore(errorDiv, form.firstChild);
        
        // Remove error after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentNode) {
                errorDiv.parentNode.removeChild(errorDiv);
            }
        }, 5000);
    },
    
    // Show success message
    showSuccess: (message) => {
        const successDiv = document.createElement('div');
        successDiv.className = 'success-message';
        successDiv.style.cssText = `
            background: #2ecc71;
            color: White;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            text-align: center;
            animation: fadeIn 0.3s ease-in;
        `;
        successDiv.textContent = message;
        
        const form = document.getElementById('floodForm');
        form.insertBefore(successDiv, form.firstChild);
        
        // Remove success message after 3 seconds
        setTimeout(() => {
            if (successDiv.parentNode) {
                successDiv.parentNode.removeChild(successDiv);
            }
        }, 3000);
    }
};

// API service
const APIService = {
    // Make API request
    request: async (endpoint, data = null) => {
        const options = {
            method: data ? 'POST' : 'GET',
            headers: {
                'Content-Type': 'application/json',
            },
            timeout: CONFIG.defaultTimeout
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        try {
            const response = await fetch(endpoint, options);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const result = await response.json();
            return result;
        } catch (error) {
            console.error('API request failed:', error);
            throw new Error('Failed to connect to prediction service');
        }
    },
    
    // Get model information
    getModelInfo: async () => {
        return await APIService.request(CONFIG.apiEndpoint);
    },
    
    // Predict flood risk
    predictFloodRisk: async (formData) => {
        return await APIService.request(CONFIG.apiEndpoint, formData);
    }
};

// Sample data manager
const SampleDataManager = {
    samples: [
        {
            name: "Westminster",
            populationDensity: 12000,
            avgElevation: 15,
            areaKm2: 21.5,
            riverDensity: 0.8,
            avgRainfall: 2.5,
            maxRainfall: 15.2,
            avgFlow: 2.1,
            maxLevel: 1.8,
            description: "Central London borough with high population density"
        },
        {
            name: "Camden",
            populationDensity: 9800,
            avgElevation: 45,
            areaKm2: 21.8,
            riverDensity: 0.6,
            avgRainfall: 2.8,
            maxRainfall: 12.5,
            avgFlow: 1.8,
            maxLevel: 1.5,
            description: "North London borough with moderate elevation"
        },
        {
            name: "Tower Hamlets",
            populationDensity: 16000,
            avgElevation: 8,
            areaKm2: 19.8,
            riverDensity: 1.2,
            avgRainfall: 3.2,
            maxRainfall: 18.5,
            avgFlow: 3.2,
            maxLevel: 2.1,
            description: "East London borough with high flood risk"
        },
        {
            name: "Richmond upon Thames",
            populationDensity: 3200,
            avgElevation: 25,
            areaKm2: 57.4,
            riverDensity: 0.9,
            avgRainfall: 2.1,
            maxRainfall: 10.5,
            avgFlow: 1.5,
            maxLevel: 1.2,
            description: "Southwest London borough with lower risk"
        }
    ],
    
    populateSample: (index) => {
        const sample = SampleDataManager.samples[index];
        if (!sample) return;
        
        document.getElementById('regionName').value = sample.name;
        document.getElementById('populationDensity').value = sample.populationDensity;
        document.getElementById('avgElevation').value = sample.avgElevation;
        document.getElementById('areaKm2').value = sample.areaKm2;
        document.getElementById('riverDensity').value = sample.riverDensity;
        document.getElementById('avgRainfall').value = sample.avgRainfall;
        document.getElementById('maxRainfall').value = sample.maxRainfall;
        document.getElementById('avgFlow').value = sample.avgFlow;
        document.getElementById('maxLevel').value = sample.maxLevel;
        
        Utils.showSuccess(`Loaded sample data for ${sample.name}: ${sample.description}`);
    }
};

// Results display manager
const ResultsManager = {
    displayResults: (formData, prediction) => {
        const riskScore = prediction.riskScore;
        const riskLevel = document.getElementById('riskLevel');
        const riskDetails = document.getElementById('riskDetails');
        
        let riskClass, riskText, riskDescription, riskIcon;
        
        if (riskScore < 0.3) {
            riskClass = 'risk-low';
            riskText = '🟢 LOW RISK';
            riskDescription = 'This region has a low probability of flooding based on current conditions.';
            riskIcon = '✅';
        } else if (riskScore < 0.7) {
            riskClass = 'risk-medium';
            riskText = '🟡 MEDIUM RISK';
            riskDescription = 'This region has a moderate probability of flooding. Monitor conditions closely.';
            riskIcon = '⚠️';
        } else {
            riskClass = 'risk-high';
            riskText = '🔴 HIGH RISK';
            riskDescription = 'This region has a high probability of flooding. Take immediate precautions.';
            riskIcon = '🚨';
        }
        
        riskLevel.className = `risk-level ${riskClass}`;
        riskLevel.innerHTML = `
            <div>${riskText}</div>
            <div style="font-size: 1rem; margin-top: 10px; opacity: 0.9;">
                Risk Score: ${Utils.formatNumber(riskScore * 100)}%
            </div>
        `;
        
        riskDetails.innerHTML = `
            <h3>${riskIcon} Risk Assessment for ${formData.regionName}</h3>
            <p>${riskDescription}</p>
            
            <h4>Risk Factor Breakdown:</h4>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">${Utils.formatNumber(prediction.riskFactors.rainfall * 100)}%</div>
                    <div class="stat-label">Rainfall Impact</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${Utils.formatNumber(prediction.riskFactors.elevation * 100)}%</div>
                    <div class="stat-label">Elevation Risk</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${Utils.formatNumber(prediction.riskFactors.population * 100)}%</div>
                    <div class="stat-label">Population Impact</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${Utils.formatNumber(prediction.riskFactors.riverDensity * 100)}%</div>
                    <div class="stat-label">River Density</div>
                </div>
            </div>
            
            <h4>Input Parameters:</h4>
            <ul class="feature-list">
                <li>Population Density: ${Utils.formatLargeNumber(formData.populationDensity)} people/km²</li>
                <li>Average Elevation: ${Utils.formatNumber(formData.avgElevation)} m</li>
                <li>Area: ${Utils.formatNumber(formData.areaKm2)} km²</li>
                <li>River Density: ${Utils.formatNumber(formData.riverDensity)} km/km²</li>
                <li>30-day Avg Rainfall: ${Utils.formatNumber(formData.avgRainfall)} mm</li>
                <li>30-day Max Rainfall: ${Utils.formatNumber(formData.maxRainfall)} mm</li>
                <li>30-day Avg Flow: ${Utils.formatNumber(formData.avgFlow)} m³/s</li>
                <li>30-day Max Level: ${Utils.formatNumber(formData.maxLevel)} m</li>
            </ul>
            
            <div style="background: #e8f4fd; padding: 20px; border-radius: 10px; margin-top: 20px;">
                <h4>📋 Recommendations:</h4>
                <ul>
                    ${ResultsManager.getRecommendations(riskScore)}
                </ul>
            </div>
            
            <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin-top: 15px; font-size: 0.9rem; color: #6c757d;">
                <strong>Analysis completed:</strong> ${prediction.timestamp}
            </div>
        `;
    },
    
    getRecommendations: (riskScore) => {
        if (riskScore < 0.3) {
            return `
                <li>✅ Continue regular monitoring</li>
                <li>✅ Maintain existing flood defenses</li>
                <li>✅ Review emergency plans annually</li>
                <li>✅ Keep emergency supplies updated</li>
            `;
        } else if (riskScore < 0.7) {
            return `
                <li>⚠️ Increase monitoring frequency</li>
                <li>⚠️ Check flood defenses and drainage</li>
                <li>⚠️ Prepare emergency supplies</li>
                <li>⚠️ Review evacuation routes</li>
                <li>⚠️ Monitor weather forecasts closely</li>
            `;
        } else {
            return `
                <li>🚨 Activate emergency procedures</li>
                <li>🚨 Evacuate if necessary</li>
                <li>🚨 Contact emergency services</li>
                <li>🚨 Move valuables to higher ground</li>
                <li>🚨 Avoid flooded areas</li>
            `;
        }
    }
};

// Form handler
const FormHandler = {
    init: () => {
        const form = document.getElementById('floodForm');
        form.addEventListener('submit', FormHandler.handleSubmit);
        
        // Add real-time validation
        const inputs = form.querySelectorAll('input[type="number"]');
        inputs.forEach(input => {
            input.addEventListener('blur', FormHandler.validateInput);
        });
    },
    
    handleSubmit: async (e) => {
        e.preventDefault();
        
        const formData = FormHandler.getFormData();
        
        // Validate form data
        const errors = Utils.validateFormData(formData);
        if (errors.length > 0) {
            Utils.showError(errors.join(', '));
            return;
        }
        
        // Show loading
        FormHandler.showLoading(true);
        
        // BAD: No error handling, no user feedback, and doesn't follow best practices.
        // The code below is intentionally poor as per the prompt "bad".
        let resp = await APIService.predictFloodRisk(formData);
        if (resp.status == 'success') {
            ResultsManager.displayResults(formData, resp.data);
            document.getElementById('results').style.display = 'block';
        }
        FormHandler.showLoading(false);
    },
    
    getFormData: () => {
        return {
            regionName: document.getElementById('regionName').value.trim(),
            populationDensity: parseFloat(document.getElementById('populationDensity').value),
            avgElevation: parseFloat(document.getElementById('avgElevation').value),
            areaKm2: parseFloat(document.getElementById('areaKm2').value),
            riverDensity: parseFloat(document.getElementById('riverDensity').value),
            avgRainfall: parseFloat(document.getElementById('avgRainfall').value),
            maxRainfall: parseFloat(document.getElementById('maxRainfall').value),
            avgFlow: parseFloat(document.getElementById('avgFlow').value),
            maxLevel: parseFloat(document.getElementById('maxLevel').value)
        };
    },
    
    validateInput: (e) => {
        const input = e.target;
        const value = parseFloat(input.value);
        
        if (isNaN(value) || value < 0) {
            input.style.borderColor = '#e74c3c';
            input.style.boxShadow = '0 0 0 3px rgba(231, 76, 60, 0.1)';
        } else {
            input.style.borderColor = '#2ecc71';
            input.style.boxShadow = '0 0 0 3px rgba(46, 204, 113, 0.1)';
        }
    },
    
    showLoading: (show) => {
        const loading = document.getElementById('loading');
        const results = document.getElementById('results');
        
        if (show) {
            loading.style.display = 'block';
            results.style.display = 'none';
        } else {
            loading.style.display = 'none';
        }
    }
};

// Initialize application
document.addEventListener('DOMContentLoaded', () => {
    // Initialize form handler
    FormHandler.init();
    
    // Sample buttons are handled in index.html
    
    // Load model information
    APIService.getModelInfo()
        .then(info => {
            console.log('Model info loaded:', info);
        })
        .catch(error => {
            console.warn('Could not load model info:', error);
        });
});

// Export for global access
window.SampleDataManager = SampleDataManager;
