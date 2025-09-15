/**
 * AI Bot Web UI - Main Application JavaScript
 */

class AIBotUI {
    constructor() {
        this.apiBase = '';
        this.currentAnalysis = null;
        this.currentSignals = null;
        this.loadingModal = null;

        this.initializeEventListeners();
        this.loadSystemStatus();
        this.loadSettings();
    }

    initializeEventListeners() {
        // Settings modal
        document.getElementById('settingsBtn').addEventListener('click', () => {
            const modal = new bootstrap.Modal(document.getElementById('settingsModal'));
            modal.show();
        });

        // Save settings
        document.getElementById('saveSettingsBtn').addEventListener('click', () => {
            this.saveSettings();
        });

        // Initialize system
        document.getElementById('initializeBtn').addEventListener('click', () => {
            this.initializeSystem();
        });

        // Analysis form
        document.getElementById('analysisForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.runAnalysis();
        });

        // Generate signals button
        document.getElementById('generateSignalsBtn').addEventListener('click', () => {
            this.generateSignals();
        });

        // Debug: Add double-click to force hide modal
        document.getElementById('generateSignalsBtn').addEventListener('dblclick', () => {
            console.log('DEBUG: Force hiding modal via double-click');
            this.hideLoadingModal();
        });

        // Generate HFT config button
        document.getElementById('generateConfigBtn').addEventListener('click', () => {
            this.generateHFTConfig();
        });

        // Auto-refresh system status
        setInterval(() => {
            this.loadSystemStatus();
        }, 10000); // Every 10 seconds
    }

    async loadSystemStatus() {
        try {
            const response = await fetch('/api/analyzer/status');
            const data = await response.json();

            if (data.error) {
                this.updateSystemStatus('error', 0, 0);
                return;
            }

            const status = data.initialized ? 'initialized' : 'not-initialized';
            const sourcesCount = data.available_sources ? data.available_sources.length : 0;
            const modulesCount = data.available_modules ? data.available_modules.length : 0;

            this.updateSystemStatus(status, sourcesCount, modulesCount);

        } catch (error) {
            console.error('Error loading system status:', error);
            this.updateSystemStatus('error', 0, 0);
        }
    }

    updateSystemStatus(status, sourcesCount, modulesCount) {
        const statusElement = document.getElementById('analyzerStatus');
        const sourcesElement = document.getElementById('newsSourcesCount');
        const modulesElement = document.getElementById('modulesCount');

        // Update status badge
        statusElement.className = 'badge';
        switch (status) {
            case 'initialized':
                statusElement.classList.add('bg-success');
                statusElement.textContent = 'Initialized';
                break;
            case 'not-initialized':
                statusElement.classList.add('bg-warning');
                statusElement.textContent = 'Not Initialized';
                break;
            default:
                statusElement.classList.add('bg-danger');
                statusElement.textContent = 'Error';
        }

        // Update counts
        sourcesElement.textContent = sourcesCount;
        modulesElement.textContent = modulesCount;

        // Enable/disable analyze button based on status
        const analyzeBtn = document.getElementById('analyzeBtn');
        analyzeBtn.disabled = status !== 'initialized';
    }

    async loadSettings() {
        try {
            const response = await fetch('/api/config');
            const data = await response.json();

            if (data.api_keys) {
                // Anthropic not needed - using FinBERT
                document.getElementById('newsApiKey').value = data.api_keys.news_api || '';
                document.getElementById('alphaVantageKey').value = data.api_keys.alpha_vantage || '';
            }
        } catch (error) {
            console.error('Error loading settings:', error);
        }
    }

    async saveSettings() {
        const apiKeys = {
            news_api: document.getElementById('newsApiKey').value,
            alpha_vantage: document.getElementById('alphaVantageKey').value
        };

        try {
            const response = await fetch('/api/config/api-keys', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ api_keys: apiKeys })
            });

            const data = await response.json();

            if (data.success) {
                this.showAlert('Settings saved successfully!', 'success');
                const modal = bootstrap.Modal.getInstance(document.getElementById('settingsModal'));
                modal.hide();
                this.addLogEntry('Settings updated', 'success');
            } else {
                this.showAlert('Error saving settings: ' + data.error, 'error');
            }
        } catch (error) {
            this.showAlert('Error saving settings: ' + error.message, 'error');
        }
    }

    async initializeSystem() {
        const btn = document.getElementById('initializeBtn');
        const originalText = btn.innerHTML;
        
        btn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i> Initializing...';
        btn.disabled = true;

        try {
            const response = await fetch('/api/analyzer/initialize', {
                method: 'POST'
            });

            const data = await response.json();

            if (data.success) {
                this.addLogEntry('System initialized successfully', 'success');
                this.loadSystemStatus();
            } else {
                this.addLogEntry('Initialization failed: ' + data.error, 'error');
                this.showAlert('Initialization failed: ' + data.error, 'error');
            }
        } catch (error) {
            this.addLogEntry('Initialization error: ' + error.message, 'error');
            this.showAlert('Initialization error: ' + error.message, 'error');
        } finally {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    }

    async runAnalysis() {
        const symbol = document.getElementById('symbolInput').value.trim().toUpperCase();
        const limit = parseInt(document.getElementById('limitInput').value);

        if (!symbol) {
            this.showAlert('Please enter a stock symbol', 'warning');
            return;
        }

        this.showLoadingModal('Analyzing news for ' + symbol + '...');
        this.addLogEntry(`Starting analysis for ${symbol}`, 'info');

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ symbol, limit })
            });

            const data = await response.json();

            if (data.success) {
                this.currentAnalysis = data;
                this.displayAnalysisResults(data);
                this.addLogEntry(`Analysis completed for ${symbol}`, 'success');
            } else {
                this.showAlert('Analysis failed: ' + data.error, 'error');
                this.addLogEntry(`Analysis failed: ${data.error}`, 'error');
            }
        } catch (error) {
            this.showAlert('Analysis error: ' + error.message, 'error');
            this.addLogEntry(`Analysis error: ${error.message}`, 'error');
        } finally {
            this.hideLoadingModal();
        }
    }

    displayAnalysisResults(data) {
        document.getElementById('analyzedSymbol').textContent = data.symbol;
        document.getElementById('articlesCount').textContent = data.total_articles;
        document.getElementById('analysisTimestamp').textContent = new Date(data.timestamp).toLocaleString();

        // Display analysis module results
        const resultsContainer = document.getElementById('analysisModuleResults');
        resultsContainer.innerHTML = '';

        for (const [moduleName, result] of Object.entries(data.analysis_results)) {
            const moduleDiv = this.createAnalysisModuleElement(moduleName, result);
            resultsContainer.appendChild(moduleDiv);
        }

        // Display sample articles
        this.displaySampleArticles(data.sample_articles);

        // Show results card
        document.getElementById('resultsCard').style.display = 'block';
        this.slowScrollTo('resultsCard');
    }

    createAnalysisModuleElement(moduleName, result) {
        const div = document.createElement('div');
        div.className = 'analysis-module slide-in';

        const confidence = result.confidence;
        const confidenceClass = confidence >= 0.7 ? 'high' : confidence >= 0.4 ? 'medium' : 'low';

        let specificContent = '';
        if (result.metadata) {
            if (result.metadata.sentiment_score !== undefined) {
                const sentiment = result.metadata.sentiment_score;
                const sentimentLabel = sentiment > 0.3 ? 'Bullish' : sentiment < -0.3 ? 'Bearish' : 'Neutral';
                const sentimentClass = sentiment > 0.3 ? 'text-success' : sentiment < -0.3 ? 'text-danger' : 'text-warning';
                
                specificContent = `
                    <div class="mt-2">
                        <strong>Sentiment:</strong> 
                        <span class="${sentimentClass}">${sentimentLabel} (${sentiment.toFixed(2)})</span>
                    </div>
                    <div class="mt-1">
                        <strong>Label:</strong> ${result.metadata.sentiment_label}
                    </div>
                `;
            }
        }

        div.innerHTML = `
            <div class="module-header">
                <span class="module-name">${moduleName.replace('_', ' ')}</span>
                <span class="badge bg-info">${(confidence * 100).toFixed(1)}%</span>
            </div>
            <div class="confidence-bar">
                <div class="confidence-fill ${confidenceClass}" style="width: ${confidence * 100}%"></div>
            </div>
            <div class="mt-2">
                <small class="text-muted">
                    Processing time: ${result.processing_time_ms.toFixed(1)}ms
                </small>
            </div>
            ${specificContent}
        `;

        return div;
    }

    displaySampleArticles(articles) {
        const container = document.getElementById('sampleArticles');
        container.innerHTML = '';

        articles.slice(0, 3).forEach((article, index) => {
            const articleDiv = document.createElement('div');
            articleDiv.className = 'article-item slide-in';
            articleDiv.style.animationDelay = `${index * 0.1}s`;

            const publishedDate = new Date(article.published_date).toLocaleDateString();

            articleDiv.innerHTML = `
                <div class="article-title">${article.title}</div>
                <div class="article-meta">
                    <span><i class="fas fa-newspaper me-1"></i>${article.source}</span>
                    <span><i class="fas fa-calendar me-1"></i>${publishedDate}</span>
                </div>
            `;

            container.appendChild(articleDiv);
        });
    }

    async generateSignals() {
        if (!this.currentAnalysis) {
            this.showAlert('No analysis data available', 'warning');
            return;
        }

        this.showLoadingModal('Generating trading signals...');
        this.addLogEntry('Generating trading signals', 'info');

        try {
            const response = await fetch('/api/generate-signals', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    symbol: this.currentAnalysis.symbol,
                    analysis_results: this.currentAnalysis.analysis_results
                })
            });

            const data = await response.json();

            // IMMEDIATELY hide modal after getting response
            this.hideLoadingModal();

            // NUCLEAR OPTION: Force hide again after 50ms
            setTimeout(() => {
                this.hideLoadingModal();
            }, 50);

            if (data.success) {
                this.currentSignals = data.signals;
                this.displayTradingSignals(data.signals);
                this.addLogEntry(`Generated ${data.total_signals} trading signals`, 'success');
                document.getElementById('generateConfigBtn').style.display = 'inline-block';
            } else {
                this.showAlert('Signal generation failed: ' + data.error, 'error');
                this.addLogEntry('Signal generation failed: ' + data.error, 'error');
            }
        } catch (error) {
            // IMMEDIATELY hide modal on any error too
            this.hideLoadingModal();

            // NUCLEAR OPTION: Force hide again after 50ms
            setTimeout(() => {
                this.hideLoadingModal();
            }, 50);

            this.showAlert('Signal generation error: ' + error.message, 'error');
            this.addLogEntry('Signal generation error: ' + error.message, 'error');
        }
    }

    displayTradingSignals(signals) {
        try {
            console.log('Displaying trading signals:', signals);
            const container = document.getElementById('tradingSignals');
            if (!container) {
                throw new Error('Trading signals container not found');
            }

            container.innerHTML = '';

            signals.forEach((signal, index) => {
                console.log(`Creating signal element ${index + 1}:`, signal);
                const signalDiv = this.createSignalElement(signal, index);
                container.appendChild(signalDiv);
            });

            const signalsCard = document.getElementById('signalsCard');
            if (!signalsCard) {
                throw new Error('Signals card not found');
            }

            signalsCard.style.display = 'block';
            console.log('Signals card made visible');

            // Use simple scroll instead of slow scroll to avoid potential issues
            try {
                signalsCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
                console.log('Simple scroll to signals card completed');
            } catch (scrollError) {
                console.warn('Simple scroll failed, trying slowScrollTo:', scrollError);
                this.slowScrollTo('signalsCard');
            }

            console.log('Trading signals display completed successfully');
        } catch (error) {
            console.error('Error displaying trading signals:', error);
            this.showAlert('Error displaying trading signals: ' + error.message, 'error');
            this.addLogEntry('Error displaying trading signals: ' + error.message, 'error');
            throw error; // Re-throw to ensure the finally block still executes
        }
    }

    createSignalElement(signal, index) {
        try {
            console.log(`Creating signal element for signal:`, signal);
            const div = document.createElement('div');

            // Safely check signal_type
            const signalType = signal.signal_type || 'hold';
            const signalClass = signalType.includes('buy') ? 'buy' :
                               signalType.includes('sell') ? 'sell' : 'hold';

            div.className = `signal-card ${signalClass} slide-in`;
            div.style.animationDelay = `${index * 0.1}s`;

            const signalIcon = signalClass === 'buy' ? 'fa-arrow-up' :
                              signalClass === 'sell' ? 'fa-arrow-down' : 'fa-minus';

            // Safely access properties with defaults
            const confidence = signal.confidence || 0;
            const expectedReturn = signal.expected_return || 0;
            const riskScore = signal.risk_score || 0;
            const timeHorizon = signal.time_horizon || 'unknown';
            const rationale = signal.rationale || 'No rationale provided';

            div.innerHTML = `
                <div class="signal-header">
                    <div class="signal-type">
                        <i class="fas ${signalIcon} me-2"></i>
                        ${signalType.replace('_', ' ')}
                    </div>
                    <div class="badge bg-secondary">
                        ${timeHorizon.replace('_', ' ')}
                    </div>
                </div>
                <div class="signal-metrics">
                    <div class="signal-metric">
                        <div class="signal-metric-label">Confidence</div>
                        <div class="signal-metric-value">${(confidence * 100).toFixed(1)}%</div>
                    </div>
                    <div class="signal-metric">
                        <div class="signal-metric-label">Expected Return</div>
                        <div class="signal-metric-value">${(expectedReturn * 100).toFixed(1)}%</div>
                    </div>
                    <div class="signal-metric">
                        <div class="signal-metric-label">Risk Score</div>
                        <div class="signal-metric-value">${(riskScore * 100).toFixed(1)}%</div>
                    </div>
                </div>
                <div class="mt-3">
                    <small class="text-muted">
                        <i class="fas fa-info-circle me-1"></i>
                        ${rationale}
                    </small>
                </div>
            `;

            console.log(`Signal element created successfully for index ${index}`);
            return div;
        } catch (error) {
            console.error('Error creating signal element:', error, 'Signal data:', signal);
            throw error;
        }
    }

    async generateHFTConfig() {
        if (!this.currentAnalysis || !this.currentSignals) {
            this.showAlert('Analysis and signals data required', 'warning');
            return;
        }

        this.showLoadingModal('Generating HFT strategy configuration...');
        this.addLogEntry('Generating HFT configuration', 'info');

        try {
            const response = await fetch('/api/generate-hft-config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    symbol: this.currentAnalysis.symbol,
                    analysis_results: this.currentAnalysis.analysis_results,
                    signals: this.currentSignals,
                    exchange: 'NSE' // Default exchange
                })
            });

            const data = await response.json();

            if (data.success) {
                this.displayHFTConfig(data.config);
                this.addLogEntry('HFT configuration generated successfully', 'success');
            } else {
                this.showAlert('HFT config generation failed: ' + data.error, 'error');
                this.addLogEntry('HFT config generation failed: ' + data.error, 'error');
            }
        } catch (error) {
            this.showAlert('HFT config generation error: ' + error.message, 'error');
            this.addLogEntry('HFT config generation error: ' + error.message, 'error');
        } finally {
            this.hideLoadingModal();
        }
    }

    displayHFTConfig(config) {
        document.getElementById('strategyName').textContent = config.name;
        document.getElementById('configPath').textContent = config.file_path;
        document.getElementById('yamlConfig').textContent = config.yaml;

        document.getElementById('configCard').style.display = 'block';
        this.slowScrollTo('configCard');
    }

    // Helper methods
    slowScrollTo(elementId) {
        try {
            console.log(`Attempting to scroll to element: ${elementId}`);
            const element = document.getElementById(elementId);
            if (!element) {
                console.warn(`Element with ID '${elementId}' not found for scrolling`);
                return;
            }

            const elementPosition = element.offsetTop - 100; // Add some padding from top
            const startPosition = window.pageYOffset;
            const distance = elementPosition - startPosition;
            const duration = 2000; // 2 seconds for very slow scroll
            let start = null;

            function animation(currentTime) {
                try {
                    if (start === null) start = currentTime;
                    const timeElapsed = currentTime - start;
                    const run = ease(timeElapsed, startPosition, distance, duration);
                    window.scrollTo(0, run);
                    if (timeElapsed < duration) requestAnimationFrame(animation);
                } catch (error) {
                    console.error('Error in scroll animation:', error);
                }
            }

            function ease(t, b, c, d) {
                t /= d / 2;
                if (t < 1) return c / 2 * t * t + b;
                t--;
                return -c / 2 * (t * (t - 2) - 1) + b;
            }

            requestAnimationFrame(animation);
            console.log(`Scroll animation started for element: ${elementId}`);
        } catch (error) {
            console.error(`Error in slowScrollTo for element '${elementId}':`, error);
        }
    }

    showLoadingModal(message) {
        document.getElementById('loadingMessage').textContent = message;
        if (!this.loadingModal) {
            this.loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'), {
                backdrop: 'static',
                keyboard: false
            });
        }
        this.loadingModal.show();
    }

    hideLoadingModal() {
        try {
            console.log('Attempting to hide loading modal...');

            // Method 1: Use stored Bootstrap modal instance
            if (this.loadingModal) {
                console.log('Hiding modal using stored instance');
                this.loadingModal.hide();
                // Force a disposal and recreation for static modals
                setTimeout(() => {
                    if (document.querySelector('.modal-backdrop')) {
                        this.loadingModal.dispose();
                        this.loadingModal = null;
                        this.forceHideModal();
                    }
                }, 200);
                return;
            }

            // Method 2: Get existing instance
            const modalElement = document.getElementById('loadingModal');
            const modalInstance = bootstrap.Modal.getInstance(modalElement);

            if (modalInstance) {
                console.log('Hiding modal using getInstance');
                modalInstance.hide();
                setTimeout(() => {
                    if (document.querySelector('.modal-backdrop')) {
                        this.forceHideModal();
                    }
                }, 200);
                return;
            }

            // Method 3: Force hide immediately
            this.forceHideModal();

        } catch (error) {
            console.error('Error hiding modal:', error);
            this.forceHideModal();
        }
    }

    forceHideModal() {
        console.log('Force hiding modal manually');
        const modalElement = document.getElementById('loadingModal');

        // Remove all modal-related classes and attributes
        modalElement.classList.remove('show', 'fade');
        modalElement.style.display = 'none';
        modalElement.setAttribute('aria-hidden', 'true');
        modalElement.removeAttribute('aria-modal');
        modalElement.removeAttribute('role');

        // Remove ALL backdrops
        document.querySelectorAll('.modal-backdrop').forEach(backdrop => {
            backdrop.remove();
        });

        // Clean up body completely
        document.body.classList.remove('modal-open');
        document.body.style.overflow = '';
        document.body.style.paddingRight = '';

        console.log('Modal force hidden');
    }

    showAlert(message, type = 'info') {
        // Create toast notification
        const toast = document.createElement('div');
        toast.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
        toast.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        
        toast.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.remove();
        }, 5000);
    }

    addLogEntry(message, type = 'info') {
        const logsContainer = document.getElementById('systemLogs');
        const logEntry = document.createElement('div');
        logEntry.className = `log-entry ${type}`;
        
        const timestamp = new Date().toLocaleTimeString();
        logEntry.textContent = `[${timestamp}] ${message}`;
        
        logsContainer.appendChild(logEntry);
        logsContainer.scrollTop = logsContainer.scrollHeight;
        
        // Keep only last 50 log entries
        const entries = logsContainer.children;
        if (entries.length > 50) {
            logsContainer.removeChild(entries[0]);
        }
    }
}

// Global function for quick analysis buttons
function analyzeSymbol(symbol) {
    document.getElementById('symbolInput').value = symbol;
    const form = document.getElementById('analysisForm');
    form.dispatchEvent(new Event('submit'));
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new AIBotUI();
});