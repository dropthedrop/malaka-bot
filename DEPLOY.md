# 🚀 MALAKA Bot Cloud Deployment Guide

## Quick Deploy Options

### Option 1: Railway (Recommended)
1. **Visit**: https://railway.app
2. **Sign up** with GitHub
3. **Click "Deploy from GitHub repo"**
4. **Select this repository**
5. **Set Environment Variable**:
   - Name: `MALAKA_BOT_TOKEN`
   - Value: `8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo`
6. **Deploy!** ✨

### Option 2: Render
1. **Visit**: https://render.com
2. **Sign up** with GitHub
3. **New Web Service**
4. **Connect GitHub repo**
5. **Settings**:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python run_with_monitoring.py`
6. **Environment Variables**:
   - `MALAKA_BOT_TOKEN` = `8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo`
7. **Deploy!** ✨

### Option 3: Heroku
1. **Visit**: https://heroku.com
2. **Create new app**
3. **Connect GitHub**
4. **Config Vars**:
   - `MALAKA_BOT_TOKEN` = `8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo`
5. **Deploy!** ✨

## Files Included for Cloud Deployment

- ✅ `Procfile` - Tells cloud how to run the bot
- ✅ `requirements.txt` - Python dependencies  
- ✅ `runtime.txt` - Python version
- ✅ `malaka_bot_stable.py` - Main bot code (memory optimized)
- ✅ `run_with_monitoring.py` - Cloud runner with error handling
- ✅ `README.md` - Documentation

## Environment Variables

Set this on your cloud platform:
```
MALAKA_BOT_TOKEN=8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo
```

## Test Your Deployment

After deployment:
1. **Find your bot**: @MalakaRanksBot
2. **Create a test group**
3. **Add the bot to the group**
4. **Test commands**:
   ```
   /start
   /rank6
   /myrank
   ```

## Troubleshooting

### Bot doesn't respond
- Check environment variables are set correctly
- Check logs in your cloud dashboard
- Verify bot token is correct

### "Conflict" errors
- Only one instance can run at a time
- Stop any local instances
- Redeploy if needed

### Memory issues
- The bot includes OOM protection
- Auto-restarts on memory pressure
- Uses efficient caching

## Support

If you need help:
1. Check the cloud platform logs
2. Verify environment variables
3. Test locally first with `python malaka_bot_stable.py`

---

🇬🇷 **Ready to deploy your MALAKA bot to the cloud!** 🎉