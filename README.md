# 🐦 Twitter Political Scraper

Scraper tweets otomatis dengan Python + MySQL. Mendukung multiple auth methods (API, Cookies, Browser Automation).

---

## ⚡ Quick Start (3 Langkah)

### 1️⃣ Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2️⃣ Setup Credentials di `.env`
```dotenv
TWITTER_AUTH_TOKEN=9c357d2fc58977679084bf4a8e0fa393da1b5395
TWITTER_CT0=c21126c4e15273e13c4954109329e9d92d0577c6de0d30f12a2cdd27a40022f9362ef90b9ba4edefde239bde837925cb12fd4c61c3a52761190b2ff381f5b5d918826c762018b94ca2f56373d11a3799
```

### 3️⃣ Jalankan!
```powershell
python RUN_SCRAPER.py
```

✅ Tweets akan disimpan otomatis ke MySQL database.

---

## 📁 Project Structure

```
scrapping/
├── config/
│   ├── __init__.py
│   └── config.py              # Centralized config (load from .env)
├── database/
│   ├── __init__.py
│   └── connection.py          # SQLAlchemy ORM + MySQL connection
├── models/
│   ├── __init__.py
│   ├── base.py                # Base ORM model
│   └── twitter_tweet.py       # Tweet data model
├── scrapers/
│   ├── __init__.py
│   └── twitter_scraper.py     # Main scraping logic (auto-detect best auth)
├── tools/
│   ├── __init__.py
│   ├── logger.py              # Logging utility
│   └── check_twitter_auth.py  # Test Twitter auth cookies
├── RUN_SCRAPER.py             # 🚀 Main runner - jalankan ini!
├── test_db.py                 # 🧪 Database connection test
├── requirements.txt           # Python dependencies
├── .env                       # Local config (DO NOT commit)
├── .env.example               # Config template
└── README.md                  # This file
```

---

## 🔐 Authentication Methods

Scraper **otomatis mencoba** ini dalam urutan (fallback):

| Priority | Method | Setup | Speed | Notes |
|----------|--------|-------|-------|-------|
| 1️⃣ | Twitter API v2 | `TWITTER_BEARER_TOKEN` | ⚡ Cepat | Most reliable |
| 2️⃣ | **Env Cookies** | `TWITTER_AUTH_TOKEN` + `TWITTER_CT0` | ⚡ Cepat | ⭐ Recommended |
| 3️⃣ | Browser Cookies | Auto-read from Chrome | ⚡ Cepat | Depends on logged-in browser |
| 4️⃣ | Selenium | Browser automation | 🐢 Slow | Bypasses Cloudflare |
| 5️⃣ | Twikit | Interactive login | 🐢 Slow | Last resort |

**→ Kami setup #2 (Env Cookies) untuk Anda**

---

## 🛠️ Commands

```powershell
# Main: Jalankan scraper
python RUN_SCRAPER.py

# Test: Cek database connection
python test_db.py

# Test: Validate Twitter auth
python tools/check_twitter_auth.py

# Debug: Run with verbose logs
$env:LOG_LEVEL='DEBUG'
python -m scrapers.twitter_scraper
```

---

## 📊 Database Results

Tweets disimpan di table `twitter_tweets`:

```sql
-- Query contoh
SELECT author_username, text, category, sentiment, likes_count 
FROM twitter_tweets 
WHERE category = 'pemilu' 
ORDER BY created_at DESC 
LIMIT 20;
```

**Kolom penting:**
- `tweet_id` - Unique Twitter ID
- `text` - Tweet content (max 500 chars)
- `author_username` - Tweet author
- `author_followers` - Author follower count
- `category` - Detected: pemilu/partai/dpr/kebijakan
- `sentiment` - Detected: positive/negative/neutral
- `importance_score` - Calculated 0-1 based on engagement
- `likes_count`, `retweets_count`, `replies_count` - Engagement metrics
- `created_at_tweet` - Tweet creation time

---

## 🔧 Configuration

### `.env` Template
```dotenv
# Database
DB_USER=root
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=3306
DB_NAME=scraping_db

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Request settings
REQUEST_TIMEOUT=10
MAX_RETRIES=3

# Debug mode
DEBUG=False

# Twitter - Option 1: API Token (recommended for production)
TWITTER_BEARER_TOKEN=

# Twitter - Option 2: Explicit Cookies (setup for you)
TWITTER_AUTH_TOKEN=your_token_here
TWITTER_CT0=your_csrf_token_here

# Twitter - Option 3: Username/Password (for Twikit fallback)
TWITTER_USERNAME=
TWITTER_PASSWORD=
```

### Setup Options

**Option A: Get Cookies from Browser** (Recommended - fastest setup)
1. Open Twitter in Chrome/Edge
2. Open DevTools (F12) → Application → Cookies
3. Find `auth_token` and `ct0` values
4. Add to `.env`:
   ```dotenv
   TWITTER_AUTH_TOKEN=<value_here>
   TWITTER_CT0=<value_here>
   ```

**Option B: Twitter API Token** (Most reliable)
1. Register app at [Twitter Developer Portal](https://developer.twitter.com)
2. Generate Bearer Token
3. Add to `.env`:
   ```dotenv
   TWITTER_BEARER_TOKEN=<token_here>
   ```

---

## ⚠️ Troubleshooting

### ❌ "Login failed: 403 Cloudflare"
**Cause**: Cookies expired or invalid
**Fix**:
- Get fresh cookies from browser (see above)
- Ensure you're using same IP/network as cookie origin
- Test: `python tools/check_twitter_auth.py`

### ❌ "No tweets scraped"
**Cause**: All auth methods failed
**Fix**:
```powershell
# Check database
python test_db.py

# Check Twitter auth
python tools/check_twitter_auth.py

# Run with debug logs
$env:LOG_LEVEL='DEBUG'
python RUN_SCRAPER.py
```

### ❌ "DB connection error"
**Fix**:
```powershell
# Verify MySQL is running
# Update .env with correct credentials
# Run test
python test_db.py
```

### ❌ "Selenium/Chrome error"
**Fix**:
```powershell
pip install --upgrade selenium webdriver-manager
```

---

## 📈 Advanced Usage

### Customize Search Queries
Edit `RUN_SCRAPER.py`:
```python
SEARCH_QUERIES = [
    '#topikmu',
    'kata kunci',
    'query lainnya',
]
```

### Schedule Automatic Scraping
**Windows Task Scheduler:**
1. Open Task Scheduler
2. Create new task
3. Trigger: Daily (or your preferred interval)
4. Action: `python RUN_SCRAPER.py`

**Or use cron (Linux/Mac):**
```bash
0 * * * * cd /path/to/scrapping && python RUN_SCRAPER.py
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `requests` | HTTP requests |
| `beautifulsoup4` | HTML parsing |
| `selenium` | Browser automation |
| `webdriver-manager` | Auto ChromeDriver management |
| `browser-cookie3` | Read browser cookies |
| `twikit` | Twitter client library |
| `SQLAlchemy` | ORM |
| `PyMySQL` | MySQL driver |
| `python-dotenv` | Load .env files |

---

## 🔒 Security Best Practices

- ✅ **ALWAYS** store credentials in `.env` (local only)
- ✅ **NEVER** commit `.env` to git (it's in `.gitignore`)
- ✅ **NEVER** share auth tokens or cookies publicly
- ✅ Use Bearer Tokens for production (more secure)
- ✅ Rotate cookies/tokens regularly
- ✅ Monitor `logs/app.log` for unauthorized access attempts

---

## 📝 How It Works

```
1. RUN_SCRAPER.py (entry point)
   ↓
2. TwitterScraper.scrape() (main logic)
   ↓
3. Try auth methods (in order):
   - API v2 (Bearer Token)
   - Env Cookies (TWITTER_AUTH_TOKEN + TWITTER_CT0)
   - Browser Cookies (via browser_cookie3)
   - Selenium (headless Chrome)
   - Twikit Interactive
   ↓
4. For each method, search_via_*() extracts tweets
   ↓
5. extract_data() → parse tweet info
   ↓
6. save_to_db() → detect category/sentiment → store in MySQL
   ↓
7. Display results in logs/app.log
```

---

## 📞 Support

- Check **logs**: `logs/app.log` (verbose execution details)
- Test **DB**: `python test_db.py`
- Test **Auth**: `python tools/check_twitter_auth.py`
- Debug mode: `$env:LOG_LEVEL='DEBUG'` before running

---

## 📄 License

MIT License - feel free to use and modify

---

## 🚀 Next Steps

1. ✅ Setup `.env` with Twitter auth
2. ✅ Run `python RUN_SCRAPER.py`
3. ✅ Check results in MySQL
4. ✅ Setup automatic scheduling (optional)

**Happy scraping! 🎉**
