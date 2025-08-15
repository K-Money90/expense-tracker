# 🚀 Installation Guide

Complete step-by-step installation guide for the AI-Powered Expense Tracker.

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.9 or higher**
- **Git** for version control
- **Ollama** (optional, for AI features)
- **8GB+ RAM** recommended for AI features

## 🐍 Method 1: Quick Setup (Recommended)

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/expense-tracker.git
cd expense-tracker
```

### 2. Install Dependencies
```bash
# Install Python dependencies
pip3 install -r requirements.txt
```

### 3. Set Up AI (Optional)
```bash
# Install Ollama (macOS)
brew install ollama

# Or download from: https://ollama.ai/download

# Start Ollama service
ollama serve

# Install AI model (in another terminal)
ollama pull llama3.2:1b
```

### 4. Initialize Database
```bash
python3 create_db.py
```

### 5. Run Application
```bash
python3 app.py
```

Visit: `http://localhost:5001`

## 🔧 Method 2: Virtual Environment Setup

### 1. Create Virtual Environment
```bash
# Clone repository
git clone https://github.com/yourusername/expense-tracker.git
cd expense-tracker

# Create virtual environment
python3 -m venv expense_tracker_env

# Activate virtual environment
# macOS/Linux:
source expense_tracker_env/bin/activate
# Windows:
expense_tracker_env\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Database
```bash
python create_db.py
```

### 4. Run Application
```bash
python app.py
```

## 🐳 Method 3: Docker Setup (Advanced)

### Create Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5001

CMD ["python", "app.py"]
```

### Build and Run
```bash
docker build -t expense-tracker .
docker run -p 5001:5001 expense-tracker
```

## 🤖 AI Setup Details

### Installing Ollama

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download from [ollama.ai/download](https://ollama.ai/download)

### Starting Ollama Service
```bash
# Start the service (runs in background)
ollama serve

# Verify it's running
curl http://localhost:11434/api/tags
```

### Installing AI Models

**Recommended for 8GB RAM:**
```bash
ollama pull llama3.2:1b    # Fast, lightweight (1.3GB)
```

**Alternative models:**
```bash
ollama pull llama3.2:3b    # Better quality (3.2GB)
ollama pull phi3:mini      # Microsoft model (3.8GB)
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Port 5000 Already in Use
```bash
# macOS AirPlay uses port 5000
# App automatically uses port 5001
# If still issues, check:
lsof -i :5001
```

#### 2. Database Errors
```bash
# Reset database
rm -rf instance/
python3 create_db.py
```

#### 3. Python Module Not Found
```bash
# Ensure virtual environment is activated
source expense_tracker_env/bin/activate
pip install -r requirements.txt
```

#### 4. Ollama Connection Failed
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve
```

#### 5. AI Model Not Found
```bash
# List installed models
ollama list

# Install required model
ollama pull llama3.2:1b
```

### Performance Tips

**For 8GB RAM Macs:**
- Use `llama3.2:1b` model (recommended)
- Close other heavy applications
- Monitor memory usage with Activity Monitor

**For 16GB+ RAM:**
- Can use `llama3.2:3b` for better AI quality
- Multiple models can be installed

## 🌐 Network Access Setup

### Local Network Access
```bash
# Run on all interfaces
python3 app.py
# App automatically binds to 0.0.0.0:5001
```

### Internet Access (Development)
```bash
# Install ngrok
brew install ngrok

# Sign up at ngrok.com for authtoken
ngrok config add-authtoken YOUR_TOKEN

# Expose to internet
ngrok http 5001
```

## 📊 Database Setup Details

The application uses SQLite by default with these tables:

- **users**: User authentication
- **categories**: Expense categories  
- **expenses**: Individual transactions

### Manual Database Reset
```bash
# Stop the application
# Delete database
rm instance/expenses.db

# Recreate
python3 create_db.py

# Restart application
python3 app.py
```

## 🔒 Security Considerations

### Development
- Uses default secret key (change for production)
- Debug mode enabled
- SQLite database (fine for development)

### Production
- Set environment variable: `SECRET_KEY="your-secure-key"`
- Set `debug=False` in app.py
- Use PostgreSQL database
- Set up proper server (Gunicorn + Nginx)
- Enable HTTPS

## 🎯 Next Steps

After installation:

1. **Register Account**: Create your user account
2. **Generate Sample Data**: Test with realistic data
3. **Upload CSV**: Try with your bank statements
4. **Explore AI Features**: Click the ✨ buttons to clean descriptions
5. **Customize Categories**: Add your own expense categories

## 📞 Support

If you encounter issues:

1. Check this troubleshooting guide
2. Verify all prerequisites are installed
3. Check application logs for error messages
4. Create an issue on GitHub with:
   - Your operating system
   - Python version (`python3 --version`)
   - Error messages
   - Steps to reproduce

## 🔄 Updates

To update the application:

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Update database if needed
python3 create_db.py
```

---

**Need help?** Open an issue on GitHub or check the main README for more information.