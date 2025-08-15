# 💰 AI-Powered Expense Tracker

A modern, multi-user expense tracking web application with AI-powered transaction description cleanup, built with Flask and featuring beautiful dark mode UI.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.3+-green.svg)

## ✨ Features

### 🔐 **Multi-User Authentication**
- Secure user registration and login
- Password hashing with bcrypt
- Session management with Flask-Login
- Individual user data isolation

### 📊 **Smart Expense Management**
- **CSV Upload**: Drag & drop bank statement CSV files
- **Auto-Categorization**: Intelligent expense categorization using keyword detection
- **🤖 AI Description Cleanup**: Transform messy bank descriptions with Ollama AI
  - `AMZN MKTP US*2X3Y4Z123` → `Amazon Purchase`
  - `TST* UBER TRIP*2B3C4D` → `Uber Ride`
  - `SQ *CORNER COFFEE 123` → `Corner Coffee`

### 📈 **Interactive Analytics**
- **Pie Chart**: Spending breakdown by category with beautiful colors
- **Monthly Trends**: Line chart showing spending patterns over time
- **Smart Insights**: AI-generated insights about spending patterns
- **Statistics Dashboard**: Total spending, daily averages, top categories

### 🎨 **Modern UI/UX**
- **Dark Mode**: Toggle between light and dark themes
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Beautiful Charts**: Interactive Plotly.js visualizations
- **Modern Typography**: Clean, readable interface

### 📤 **Data Export**
- **CSV Export**: Download your expense data
- **Formatted Reports**: Clean, organized export files

### 🧪 **Testing & Development**
- **Sample Data Generator**: Generate realistic test data
- **Development Tools**: Built-in debugging and development features

## 🛠 Installation

### Prerequisites

- **Python 3.9+**
- **Ollama** (for AI features)
- **Git**

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/expense-tracker.git
cd expense-tracker
```

### 2. Set Up Python Environment

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip3 install -r requirements.txt
```

### 3. Set Up Ollama AI (Optional but Recommended)

```bash
# Install Ollama (macOS)
brew install ollama

# Start Ollama service
ollama serve

# Install lightweight model (perfect for 8GB RAM)
ollama pull llama3.2:1b
```

### 4. Initialize Database

```bash
python3 create_db.py
```

### 5. Run the Application

```bash
python3 app.py
```

The application will be available at `http://localhost:5001`

## 🚀 Quick Start

1. **Register**: Create your account at `/register`
2. **Login**: Sign in to access your dashboard
3. **Generate Sample Data**: Click "Generate Sample Data" to try the app
4. **Upload CSV**: Drag & drop your bank statement CSV file
5. **Clean Descriptions**: Click the ✨ magic button next to messy transaction descriptions
6. **Explore Analytics**: View your spending patterns in the charts

## 📁 Project Structure

```
expense_tracker/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── create_db.py          # Database initialization script
├── README.md             # This file
├── 
├── templates/            # HTML templates
│   ├── index.html        # Main dashboard
│   ├── login.html        # Login page
│   └── register.html     # Registration page
├── 
├── static/              # Static assets
│   ├── css/
│   │   ├── styles.css    # Main application styles
│   │   └── auth.css      # Authentication page styles
│   └── js/
│       └── app.js        # Frontend JavaScript
├── 
└── instance/            # Database and instance files
    └── expenses.db      # SQLite database
```

## 🔧 Configuration

### Environment Variables

You can customize the application by setting these environment variables:

```bash
export SECRET_KEY="your-super-secret-key-here"
export SQLALCHEMY_DATABASE_URI="sqlite:///expenses.db"
```

### AI Model Configuration

The app uses Llama 3.2 1B by default (optimized for 8GB RAM). To use a different model, edit `app.py`:

```python
class ExpenseDescriptionCleaner:
    def __init__(self):
        self.model = "llama3.2:3b"  # or "phi3:mini" for alternatives
```

## 📊 Supported CSV Formats

The application auto-detects common CSV formats from major banks:

- **Date columns**: Any column with "date" or "time" in the name
- **Amount columns**: Columns with "amount", "debit", or "credit"
- **Description columns**: Columns with "desc", "memo", or "transaction"

### Example CSV Format:
```csv
Date,Description,Amount
2024-01-15,"STARBUCKS STORE #12345",-5.75
2024-01-15,"AMZN MKTP US*2X3Y4Z123",-29.99
```

## 🤖 AI Features

### Description Cleanup

The AI system can clean up messy bank transaction descriptions:

**Before:**
- `DEBIT CARD PURCHASE MCDONALD'S #12345`
- `RECURRING PAYMENT AUTHORIZED PG&E EBPP`
- `CHECKCARD 1234 CHEVRON 00012345 PUMP# 03`

**After:**
- `McDonald's`
- `PG&E Electric Bill`
- `Chevron Gas Station`

### Smart Categorization

Automatic categorization using keyword detection:
- **Food & Dining**: restaurant, starbucks, mcdonalds, etc.
- **Groceries**: walmart, target, safeway, etc.
- **Transportation**: uber, gas, shell, chevron, etc.
- **Shopping**: amazon, apple, store, etc.

## 🔒 Security Features

- **Password Hashing**: Secure bcrypt password storage
- **Session Management**: Flask-Login for secure sessions
- **CSRF Protection**: Flask-WTF CSRF tokens
- **Data Isolation**: Each user only sees their own data
- **Input Validation**: Server-side validation for all inputs

## 🌐 Deployment

### Using ngrok (Development)

```bash
# Install ngrok
brew install ngrok

# Start the app
python3 app.py

# In another terminal, expose to internet
ngrok http 5001
```

### Production Deployment

For production, consider:
- Use a production WSGI server (Gunicorn)
- Set up a reverse proxy (Nginx)
- Use PostgreSQL instead of SQLite
- Set proper environment variables
- Enable HTTPS

## 🐛 Troubleshooting

### Common Issues

1. **Database Errors**: Delete `instance/expenses.db` and run `python3 create_db.py`
2. **AI Not Working**: Ensure Ollama is running with `ollama serve`
3. **Module Not Found**: Activate your virtual environment and reinstall requirements
4. **Port Already in Use**: The app uses port 5001 by default; macOS AirPlay uses 5000

### Debug Mode

The app runs in debug mode by default. For production, set:

```python
app.run(debug=False, host='0.0.0.0', port=5001)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Flask**: The web framework that powers the backend
- **Ollama**: Local AI model serving for description cleanup
- **Plotly.js**: Beautiful interactive charts
- **Font Awesome**: Icons throughout the interface
- **SQLAlchemy**: Database ORM
- **Bootstrap principles**: UI/UX inspiration

## 📞 Support

If you encounter any issues or have questions:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Search existing [Issues](https://github.com/yourusername/expense-tracker/issues)
3. Create a new issue with detailed information

---

**Built with ❤️ and AI assistance**