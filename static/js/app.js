// Expense Tracker JavaScript Application
class ExpenseTracker {
    constructor() {
        this.expenses = [];
        this.categories = [];
        this.isDarkMode = localStorage.getItem('darkMode') !== 'false'; // Default to dark mode
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.applyTheme();
        this.loadData();
    }

    setupEventListeners() {
        // Dark mode toggle
        document.getElementById('darkModeToggle').addEventListener('click', () => {
            this.toggleDarkMode();
        });

        // File upload
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');

        uploadArea.addEventListener('click', () => fileInput.click());
        uploadArea.addEventListener('dragover', this.handleDragOver.bind(this));
        uploadArea.addEventListener('dragleave', this.handleDragLeave.bind(this));
        uploadArea.addEventListener('drop', this.handleDrop.bind(this));
        fileInput.addEventListener('change', this.handleFileSelect.bind(this));

        // Quick actions
        document.getElementById('generateSampleBtn').addEventListener('click', () => {
            this.generateSampleData();
        });

        document.getElementById('refreshDataBtn').addEventListener('click', () => {
            this.loadData();
        });

        // Export CSV (renamed from PDF due to dependency issues)
        document.getElementById('exportPdfBtn').addEventListener('click', () => {
            this.exportCSV();
        });

        // Search and filter
        document.getElementById('searchInput').addEventListener('input', this.filterExpenses.bind(this));
        document.getElementById('categoryFilter').addEventListener('change', this.filterExpenses.bind(this));
    }

    toggleDarkMode() {
        this.isDarkMode = !this.isDarkMode;
        localStorage.setItem('darkMode', this.isDarkMode);
        this.applyTheme();
        
        // Update icon
        const icon = document.querySelector('#darkModeToggle i');
        icon.className = this.isDarkMode ? 'fas fa-sun' : 'fas fa-moon';
    }

    applyTheme() {
        document.documentElement.setAttribute('data-theme', this.isDarkMode ? 'dark' : 'light');
        const icon = document.querySelector('#darkModeToggle i');
        icon.className = this.isDarkMode ? 'fas fa-sun' : 'fas fa-moon';
    }

    handleDragOver(e) {
        e.preventDefault();
        document.getElementById('uploadArea').classList.add('dragover');
    }

    handleDragLeave(e) {
        e.preventDefault();
        document.getElementById('uploadArea').classList.remove('dragover');
    }

    handleDrop(e) {
        e.preventDefault();
        document.getElementById('uploadArea').classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            this.uploadFile(files[0]);
        }
    }

    handleFileSelect(e) {
        const file = e.target.files[0];
        if (file) {
            this.uploadFile(file);
        }
    }

    async uploadFile(file) {
        if (!file.name.toLowerCase().endsWith('.csv')) {
            this.showUploadStatus('Please select a CSV file', 'error');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        this.showLoading(true);
        this.showUploadStatus('Uploading and processing...', 'info');

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                this.showUploadStatus(result.message, 'success');
                await this.loadData();
            } else {
                this.showUploadStatus(result.error, 'error');
            }
        } catch (error) {
            this.showUploadStatus('Upload failed: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    showUploadStatus(message, type) {
        const statusEl = document.getElementById('uploadStatus');
        statusEl.textContent = message;
        statusEl.className = `upload-status ${type}`;
        
        if (type === 'success') {
            setTimeout(() => {
                statusEl.textContent = '';
                statusEl.className = 'upload-status';
            }, 3000);
        }
    }

    async generateSampleData() {
        this.showLoading(true);
        
        try {
            const response = await fetch('/api/sample-data', {
                method: 'POST'
            });

            const result = await response.json();

            if (response.ok) {
                this.showUploadStatus(result.message, 'success');
                await this.loadData();
            } else {
                this.showUploadStatus(result.error || 'Failed to generate sample data', 'error');
            }
        } catch (error) {
            this.showUploadStatus('Failed to generate sample data: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    async loadData() {
        this.showLoading(true);
        
        try {
            // Load expenses, analytics, and insights in parallel
            const [expensesRes, categoryRes, trendsRes, insightsRes] = await Promise.all([
                fetch('/api/expenses'),
                fetch('/api/analytics/spending-by-category'),
                fetch('/api/analytics/monthly-trends'),
                fetch('/api/analytics/insights')
            ]);

            this.expenses = await expensesRes.json();
            const categoryData = await categoryRes.json();
            const trendsData = await trendsRes.json();
            const insights = await insightsRes.json();

            // Extract unique categories for filter
            this.categories = [...new Set(this.expenses.map(e => e.category))];

            this.updateStats();
            this.updateCategoryFilter();
            this.renderExpensesTable();
            this.renderCategoryChart(categoryData);
            this.renderTrendsChart(trendsData);
            this.renderInsights(insights);
        } catch (error) {
            console.error('Failed to load data:', error);
            this.showUploadStatus('Failed to load data: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    updateStats() {
        const totalSpending = this.expenses.reduce((sum, e) => sum + e.amount, 0);
        const avgDaily = totalSpending / 30; // Rough estimate
        const transactionCount = this.expenses.length;
        
        // Find top category
        const categoryTotals = {};
        this.expenses.forEach(e => {
            categoryTotals[e.category] = (categoryTotals[e.category] || 0) + e.amount;
        });
        const topCategory = Object.keys(categoryTotals).reduce((a, b) => 
            categoryTotals[a] > categoryTotals[b] ? a : b, 'None');

        document.getElementById('totalSpending').textContent = `$${this.formatNumber(totalSpending)}`;
        document.getElementById('avgDaily').textContent = `$${this.formatNumber(avgDaily)}`;
        document.getElementById('topCategory').textContent = topCategory;
        document.getElementById('totalTransactions').textContent = this.formatNumber(transactionCount);
    }

    formatNumber(num) {
        return num.toLocaleString('en-US', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    }

    updateCategoryFilter() {
        const filterSelect = document.getElementById('categoryFilter');
        filterSelect.innerHTML = '<option value="">All Categories</option>';
        
        this.categories.forEach(category => {
            const option = document.createElement('option');
            option.value = category;
            option.textContent = category;
            filterSelect.appendChild(option);
        });
    }

    renderExpensesTable() {
        const tbody = document.getElementById('expensesTableBody');
        
        if (this.expenses.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" class="no-data">No expenses found. Upload a CSV file or generate sample data to get started.</td></tr>';
            return;
        }

        tbody.innerHTML = this.expenses.map(expense => `
            <tr>
                <td>${new Date(expense.date).toLocaleDateString()}</td>
                <td class="description-cell">
                    <span class="description-text">${expense.description}</span>
                    <button class="btn-cleanup" onclick="expenseTracker.cleanDescription(${expense.id})" title="Clean up description with AI">
                        <i class="fas fa-magic"></i>
                    </button>
                </td>
                <td>
                    <span class="category-badge" style="background-color: ${expense.category_color}">
                        ${expense.category}
                    </span>
                </td>
                <td class="amount">$${this.formatNumber(expense.amount)}</td>
            </tr>
        `).join('');
    }

    filterExpenses() {
        const searchTerm = document.getElementById('searchInput').value.toLowerCase();
        const categoryFilter = document.getElementById('categoryFilter').value;
        
        const filteredExpenses = this.expenses.filter(expense => {
            const matchesSearch = expense.description.toLowerCase().includes(searchTerm) ||
                                expense.category.toLowerCase().includes(searchTerm);
            const matchesCategory = !categoryFilter || expense.category === categoryFilter;
            
            return matchesSearch && matchesCategory;
        });

        const tbody = document.getElementById('expensesTableBody');
        
        if (filteredExpenses.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" class="no-data">No expenses match your filters.</td></tr>';
            return;
        }

        tbody.innerHTML = filteredExpenses.map(expense => `
            <tr>
                <td>${new Date(expense.date).toLocaleDateString()}</td>
                <td class="description-cell">
                    <span class="description-text">${expense.description}</span>
                    <button class="btn-cleanup" onclick="expenseTracker.cleanDescription(${expense.id})" title="Clean up description with AI">
                        <i class="fas fa-magic"></i>
                    </button>
                </td>
                <td>
                    <span class="category-badge" style="background-color: ${expense.category_color}">
                        ${expense.category}
                    </span>
                </td>
                <td class="amount">$${this.formatNumber(expense.amount)}</td>
            </tr>
        `).join('');
    }

    renderCategoryChart(data) {
        if (data.length === 0) {
            document.getElementById('categoryChart').innerHTML = '<div class="no-data">No data available</div>';
            return;
        }

        const chartData = [{
            values: data.map(d => d.amount),
            labels: data.map(d => d.category),
            type: 'pie',
            hole: 0.3,
            marker: {
                colors: data.map(d => d.color),
                line: {
                    color: getComputedStyle(document.documentElement).getPropertyValue('--bg-color'),
                    width: 2
                }
            },
            textinfo: 'percent',
            textposition: 'inside',
            textfont: {
                size: 12,
                color: 'white'
            },
            hovertemplate: '%{label}<br>$%{value:,.2f}<br>%{percent}<extra></extra>',
            pull: data.map(() => 0.05) // Slightly separate slices
        }];

        const layout = {
            showlegend: true,
            legend: {
                orientation: 'v',
                x: 1,
                y: 0.5,
                bgcolor: 'rgba(0,0,0,0)',
                font: {
                    size: 11,
                    color: getComputedStyle(document.documentElement).getPropertyValue('--text-color')
                }
            },
            margin: { t: 20, b: 20, l: 20, r: 120 },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: {
                color: getComputedStyle(document.documentElement).getPropertyValue('--text-color')
            },
            annotations: [{
                text: `Total<br>$${this.formatNumber(data.reduce((sum, d) => sum + d.amount, 0))}`,
                x: 0.5, y: 0.5,
                font: {
                    size: 14,
                    color: getComputedStyle(document.documentElement).getPropertyValue('--text-color')
                },
                showarrow: false
            }]
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('categoryChart', chartData, layout, config);
    }

    renderTrendsChart(data) {
        if (data.length === 0) {
            document.getElementById('trendsChart').innerHTML = '<div class="no-data">No data available</div>';
            return;
        }

        const chartData = [{
            x: data.map(d => d.month),
            y: data.map(d => d.amount),
            type: 'scatter',
            mode: 'lines+markers',
            line: {
                color: getComputedStyle(document.documentElement).getPropertyValue('--primary-color'),
                width: 3
            },
            marker: {
                color: getComputedStyle(document.documentElement).getPropertyValue('--primary-color'),
                size: 8
            },
            fill: 'tozeroy',
            fillcolor: 'rgba(52, 152, 219, 0.1)',
            hovertemplate: '%{x}<br>$%{y:,.2f}<extra></extra>'
        }];

        const layout = {
            xaxis: {
                title: 'Month',
                color: getComputedStyle(document.documentElement).getPropertyValue('--text-color')
            },
            yaxis: {
                title: 'Amount ($)',
                color: getComputedStyle(document.documentElement).getPropertyValue('--text-color')
            },
            margin: { t: 50, b: 80, l: 80, r: 50 },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: {
                color: getComputedStyle(document.documentElement).getPropertyValue('--text-color')
            },
            grid: {
                color: getComputedStyle(document.documentElement).getPropertyValue('--border-color')
            }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('trendsChart', chartData, layout, config);
    }

    renderInsights(insights) {
        const container = document.getElementById('insightsContainer');
        
        if (insights.length === 0) {
            container.innerHTML = '<div class="no-data">No insights available yet. Add some expenses to see insights.</div>';
            return;
        }

        container.innerHTML = insights.map(insight => `
            <div class="insight-item ${insight.severity}">
                <h4>${insight.title}</h4>
                <p>${insight.description}</p>
            </div>
        `).join('');
    }

    async exportCSV() {
        this.showLoading(true);
        
        try {
            const response = await fetch('/api/export/pdf');
            
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = url;
                a.download = `expense_report_${new Date().toISOString().split('T')[0]}.csv`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
                
                this.showUploadStatus('CSV exported successfully', 'success');
            } else {
                this.showUploadStatus('Failed to export CSV', 'error');
            }
        } catch (error) {
            this.showUploadStatus('Failed to export CSV: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    async cleanDescription(expenseId) {
        try {
            // Find the description text element
            const descriptionElement = document.querySelector(`button[onclick="expenseTracker.cleanDescription(${expenseId})"]`).previousElementSibling;
            const originalText = descriptionElement.textContent;
            
            // Show loading state
            descriptionElement.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Cleaning...';
            
            const response = await fetch(`/api/expenses/${expenseId}/clean-description`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.success) {
                // Update the description in the table
                descriptionElement.textContent = result.cleaned_description;
                
                // Update the local expenses array
                const expense = this.expenses.find(e => e.id === expenseId);
                if (expense) {
                    expense.description = result.cleaned_description;
                }
                
                this.showUploadStatus(result.message, 'success');
            } else {
                // Revert to original text on error
                descriptionElement.textContent = originalText;
                this.showUploadStatus(result.error || 'Failed to clean description', 'error');
            }
        } catch (error) {
            console.error('Error cleaning description:', error);
            this.showUploadStatus('Failed to clean description: ' + error.message, 'error');
            
            // Revert to original text on error
            const descriptionElement = document.querySelector(`button[onclick="expenseTracker.cleanDescription(${expenseId})"]`).previousElementSibling;
            if (descriptionElement && descriptionElement.textContent.includes('Cleaning...')) {
                // You'd need to store the original text somewhere to revert properly
                descriptionElement.textContent = 'Error - please refresh';
            }
        }
    }

    showLoading(show) {
        const overlay = document.getElementById('loadingOverlay');
        overlay.style.display = show ? 'flex' : 'none';
    }
}

// Initialize the application when the DOM is loaded
let expenseTracker;
document.addEventListener('DOMContentLoaded', () => {
    expenseTracker = new ExpenseTracker();
});