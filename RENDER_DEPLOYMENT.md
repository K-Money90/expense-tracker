# 🚀 Render Deployment Guide

This guide shows how to deploy the Expense Tracker to Render for free 24/7 hosting.

## 🎯 Why Render?

- **Free hosting** with 750 hours/month (enough for 24/7)
- **Automatic deployments** from GitHub
- **Free PostgreSQL database** (1GB limit)
- **HTTPS by default**
- **No server management** required
- **Better than keeping laptop running**

## 📋 Prerequisites

- GitHub account with your code pushed
- Render account (free at render.com)
- Your repository at: https://github.com/K-Money90/expense-tracker

## 🚀 Deployment Steps

### 1. Create Render Account
- Go to https://render.com
- Sign up with GitHub (recommended)
- Connect your GitHub account

### 2. Deploy the App
1. **Dashboard** → **New** → **Web Service**
2. **Connect GitHub** → Select `expense-tracker` repository
3. **Configuration:**
   - **Name**: `expense-tracker`
   - **Environment**: `Python 3`
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn --bind 0.0.0.0:$PORT app:app`
   - **Instance Type**: `Free`

### 3. Environment Variables
Add these in the Render dashboard:
- `PYTHON_VERSION`: `3.9.19`
- `SECRET_KEY`: (Generate random string)
- `OLLAMA_DISABLE`: `true`

### 4. Add Database (Optional)
1. **Dashboard** → **New** → **PostgreSQL**
2. **Name**: `expense-tracker-db`
3. **Plan**: `Free`
4. Copy the **External Database URL**
5. Add to web service as `DATABASE_URL` environment variable

## 🔧 Configuration Files

The repository includes these Render-specific files:

### `render.yaml`
Defines the entire infrastructure as code:
- Web service configuration
- Database setup
- Environment variables
- Auto-deployment settings

### `build.sh`
Build script that runs on deployment:
- Installs Python dependencies
- Creates necessary directories
- Initializes database

### Updated `requirements.txt`
Added production dependencies:
- `gunicorn` - WSGI server for production
- `psycopg2-binary` - PostgreSQL adapter

### Updated `app.py`
Production-ready changes:
- PostgreSQL support for Render
- SQLite fallback for local development
- Environment-based configuration
- AI disable option for cloud deployment

## 🎨 Features on Render

✅ **Same functionality** as local version  
✅ **Multi-user authentication**  
✅ **CSV upload and auto-categorization**  
✅ **Interactive charts and analytics**  
✅ **Smart description cleanup** (regex-based on Render)  
✅ **Dark mode and responsive design**  
✅ **Data persistence** with PostgreSQL  
✅ **Automatic HTTPS**  

## 🔄 Auto-Deployment

Once set up, every push to your GitHub `main` branch will:
1. **Trigger automatic deployment**
2. **Run build script**
3. **Update the live site**
4. **Zero downtime deployment**

## 🌐 Access Your App

After deployment, you'll get a URL like:
```
https://expense-tracker-xyz.onrender.com
```

## 📊 Differences from Local

| Feature | Local | Render |
|---------|-------|--------|
| Database | SQLite | PostgreSQL |
| AI Cleanup | Ollama (Full AI) | Regex-based |
| Hosting | Your laptop | Cloud 24/7 |
| HTTPS | No | Yes |
| Auto-restart | Manual | Automatic |
| Cost | Electricity | Free |

## 🐛 Troubleshooting

### Build Fails
- Check build logs in Render dashboard
- Ensure all dependencies in `requirements.txt`
- Verify `build.sh` has execute permissions

### Database Issues
- Ensure `DATABASE_URL` environment variable is set
- Check PostgreSQL database is created and connected
- Verify database credentials

### App Won't Start
- Check if `PORT` environment variable is available
- Ensure `gunicorn` command is correct
- Review application logs

### AI Features Not Working
- This is expected on Render (AI disabled)
- Smart cleanup still works with regex patterns
- For full AI, consider local deployment

## 💡 Tips

1. **Free tier limitations:**
   - App may sleep after 15 minutes of inactivity
   - Takes 10-30 seconds to wake up
   - 750 hours/month limit (enough for constant use)

2. **Database backup:**
   - Render provides daily backups
   - Consider periodic exports for safety

3. **Custom domain:**
   - Upgrade to paid plan for custom domain
   - Free `.onrender.com` subdomain included

4. **Monitoring:**
   - Render dashboard shows logs and metrics
   - Set up health checks for reliability

## 🎯 Next Steps

After deployment:
1. **Test all features** with the live URL
2. **Share URL** with your testers
3. **Monitor usage** in Render dashboard
4. **Set up alerts** for downtime (paid feature)

Your expense tracker is now professionally hosted and accessible 24/7! 🚀