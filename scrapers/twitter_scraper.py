"""
Simple Twitter Scraper untuk scrape isu politik
"""
import asyncio
import getpass
from twikit import Client
from datetime import datetime
from database.connection import SessionLocal
from models.twitter_tweet import TwitterTweet
from tools.logger import get_logger

import requests
import os
import browser_cookie3
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

# Selenium for browser automation (fallback when Cloudflare blocks)
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

# Prefer reading credentials from config (.env)
from config import (
    TWITTER_USERNAME as ENV_TWITTER_USERNAME,
    TWITTER_PASSWORD as ENV_TWITTER_PASSWORD,
    TWITTER_BEARER_TOKEN as ENV_TWITTER_BEARER_TOKEN,
    TWITTER_AUTH_TOKEN as ENV_TWITTER_AUTH_TOKEN,
    TWITTER_CT0 as ENV_TWITTER_CT0,
)

logger = get_logger(__name__)

class TwitterScraper:
    """Scraper untuk Twitter"""
    
    def __init__(self, username: str, password: str):
        # gunakan nilai yang diteruskan ke konstruktor
        self.username = username
        self.password = password
        self.client = None
    
    async def login(self):
        """Login ke Twitter"""
        try:
            logger.info(f"🔐 Logging in as @{self.username}...")
            self.client = Client(language='id')
            await self.client.login(
                auth_info_1=self.username,
                auth_info_2=self.username,
                password=self.password
            )
            logger.info("✅ Successfully logged in!")
            return True
        except Exception as e:
            logger.error(f"❌ Login failed: {str(e)}")
            return False
    
    async def search_tweets(self, query: str, max_tweets: int = 10):
        """Search tweets"""
        try:
            logger.info(f"🔍 Searching: {query}")
            tweets = await self.client.search_tweet(query, product='Latest')
            logger.info(f"✅ Found {len(tweets)} tweets")
            return tweets[:max_tweets]
        except Exception as e:
            logger.error(f"❌ Search error: {str(e)}")
            return []

    def search_via_api(self, query: str, max_tweets: int = 10):
        """Search using Twitter API v2 (Bearer Token) - synchronous"""
        if not ENV_TWITTER_BEARER_TOKEN:
            logger.debug("No bearer token available for API search")
            return []

        url = "https://api.twitter.com/2/tweets/search/recent"
        headers = {"Authorization": f"Bearer {ENV_TWITTER_BEARER_TOKEN}"}
        params = {
            "query": query,
            "max_results": max(10, min(100, max_tweets)),
            "tweet.fields": "created_at,public_metrics,author_id",
            "expansions": "author_id",
            "user.fields": "username,name,public_metrics,verified",
        }
        try:
            r = requests.get(url, headers=headers, params=params, timeout=15)
            r.raise_for_status()
            data = r.json()
            tweets = []
            users = {u['id']: u for u in data.get('includes', {}).get('users', [])}
            for t in data.get('data', [])[:max_tweets]:
                user = users.get(t.get('author_id'), {})
                metrics = t.get('public_metrics', {})
                tweets.append({
                    'tweet_id': t.get('id'),
                    'text': t.get('text', ''),
                    'author_username': user.get('username', '') or user.get('name', ''),
                    'author_name': user.get('name', ''),
                    'author_followers': user.get('public_metrics', {}).get('followers_count', 0),
                    'author_verified': user.get('verified', False),
                    'likes_count': metrics.get('like_count', 0),
                    'retweets_count': metrics.get('retweet_count', 0),
                    'replies_count': metrics.get('reply_count', 0),
                    'views_count': 0,
                    'created_at': datetime.fromisoformat(t.get('created_at').replace('Z', '+00:00')) if t.get('created_at') else datetime.utcnow(),
                })
            logger.info(f"✅ API search returned {len(tweets)} tweets for '{query}'")
            return tweets
        except Exception as e:
            logger.error(f"❌ API search error: {e}")
            return []

    def search_via_browser_cookies(self, query: str, max_tweets: int = 10):
        """Fallback: use browser cookies (browser_cookie3) + requests + BeautifulSoup to fetch mobile Twitter search results"""
        try:
            logger.info(f"🔍 Searching via browser cookies: {query}")
            cj = browser_cookie3.chrome(domain_name='twitter.com')
        except Exception:
            try:
                cj = browser_cookie3.edge(domain_name='twitter.com')
            except Exception:
                cj = None

        session = requests.Session()
        if cj:
            for c in cj:
                try:
                    session.cookies.set(c.name, c.value, domain=c.domain, path=c.path)
                except Exception:
                    pass

        url = f"https://mobile.twitter.com/search?q={quote_plus(query)}&f=live"
        try:
            r = session.get(url, timeout=15)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, 'html.parser')
            articles = soup.find_all('article')
            results = []
            for art in articles[:max_tweets]:
                # tweet text
                text_el = art.find(attrs={'data-testid': 'tweetText'})
                text = text_el.get_text(separator=' ', strip=True) if text_el else art.get_text(separator=' ', strip=True)[:300]
                # author
                author = ''
                name = ''
                a_user = art.find('a', href=True)
                if a_user:
                    href = a_user['href']
                    if href.startswith('/'):
                        parts = href.split('/')
                        if len(parts) > 1:
                            author = parts[1]
                # attempt to find timestamp or tweet link
                tweet_id = None
                link = art.find('a', href=True)
                if link and '/status/' in link['href']:
                    try:
                        tweet_id = link['href'].split('/status/')[1].split('?')[0]
                    except Exception:
                        tweet_id = None

                results.append({
                    'tweet_id': tweet_id or f"local_{int(datetime.utcnow().timestamp())}_{len(results)}",
                    'text': text,
                    'author_username': author or 'unknown',
                    'author_name': name or '',
                    'author_followers': 0,
                    'author_verified': False,
                    'likes_count': 0,
                    'retweets_count': 0,
                    'replies_count': 0,
                    'views_count': 0,
                    'created_at': datetime.utcnow(),
                })
            logger.info(f"✅ Browser-cookie search returned {len(results)} items for '{query}'")
            return results
        except Exception as e:
            logger.error(f"❌ Browser-cookie search error: {e}")
            return []

    def search_via_env_cookies(self, query: str, max_tweets: int = 10):
        """Use explicit cookie values from environment (.env) to create a session and fetch mobile twitter search results.
        This avoids reading browser cookies and is suitable when you have `TWITTER_AUTH_TOKEN` and `TWITTER_CT0` set.
        """
        if not ENV_TWITTER_AUTH_TOKEN or not ENV_TWITTER_CT0:
            logger.debug("No explicit env cookies (auth_token/ct0) configured")
            return []

        try:
            logger.info(f"🔍 Searching via env cookies: {query}")
            session = requests.Session()

            # Set cookies for twitter domains
            session.cookies.set('auth_token', ENV_TWITTER_AUTH_TOKEN, domain='.twitter.com')
            session.cookies.set('ct0', ENV_TWITTER_CT0, domain='.twitter.com')

            # Important headers: user-agent and csrf token header (ct0)
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                              '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'x-csrf-token': ENV_TWITTER_CT0,
                'Referer': 'https://mobile.twitter.com/',
                'Accept-Language': 'en-US,en;q=0.9,id;q=0.8'
            })

            # quick verify: ensure session can access twitter home (safe debug)
            try:
                test_r = session.get('https://mobile.twitter.com/home', timeout=10)
                if test_r.status_code == 200:
                    logger.debug('Env-cookie session appears valid (mobile.twitter.com/home returned 200)')
                else:
                    logger.debug(f'Env-cookie session test returned status: {test_r.status_code}')
            except Exception as e:
                logger.debug(f'Env-cookie session test error: {e}')

            url = f"https://mobile.twitter.com/search?q={quote_plus(query)}&f=live"
            r = session.get(url, timeout=15)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, 'html.parser')
            articles = soup.find_all('article')
            results = []
            for art in articles[:max_tweets]:
                text_el = art.find(attrs={'data-testid': 'tweetText'})
                text = text_el.get_text(separator=' ', strip=True) if text_el else art.get_text(separator=' ', strip=True)[:300]
                author = 'unknown'
                a_user = art.find('a', href=True)
                if a_user:
                    href = a_user['href']
                    if href.startswith('/'):
                        parts = href.split('/')
                        if len(parts) > 1:
                            author = parts[1]

                tweet_id = None
                link = art.find('a', href=True)
                if link and '/status/' in link['href']:
                    try:
                        tweet_id = link['href'].split('/status/')[1].split('?')[0]
                    except Exception:
                        tweet_id = None

                results.append({
                    'tweet_id': tweet_id or f"env_{int(datetime.utcnow().timestamp())}_{len(results)}",
                    'text': text,
                    'author_username': author,
                    'author_name': '',
                    'author_followers': 0,
                    'author_verified': False,
                    'likes_count': 0,
                    'retweets_count': 0,
                    'replies_count': 0,
                    'views_count': 0,
                    'created_at': datetime.utcnow(),
                })

            logger.info(f"✅ Env-cookie search returned {len(results)} items for '{query}'")
            return results
        except Exception as e:
            logger.error(f"❌ Env-cookie search error: {e}")
            return []

    def search_via_selenium(self, query: str, max_tweets: int = 10):
        """Fallback: use Selenium to open Chrome browser and extract tweets.
        Browser will execute JavaScript and bypass Cloudflare challenges.
        """
        if not SELENIUM_AVAILABLE:
            logger.error("Selenium not installed. Run: pip install selenium webdriver-manager")
            return []

        driver = None
        try:
            logger.info(f"🔍 Searching via Selenium (browser automation): {query}")
            
            # Setup Chrome options
            options = webdriver.ChromeOptions()

            # Allow turning off headless via env var for debugging (set SELENIUM_HEADLESS=0)
            headless_flag = os.environ.get('SELENIUM_HEADLESS', '1')
            if headless_flag != '0':
                options.add_argument('--headless')

            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            options.add_argument('--start-maximized')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')

            # If there's a local chrome profile directory (project folder `chrome_profile`), use it
            try:
                profile_dir = os.path.abspath(os.path.join(os.getcwd(), 'chrome_profile'))
                if os.path.exists(profile_dir):
                    options.add_argument(f"--user-data-dir={profile_dir}")
                    logger.debug(f"Using Chrome profile from: {profile_dir}")
            except Exception:
                pass
            
            # Create WebDriver
            try:
                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=options)
            except Exception as e:
                logger.error(f"Failed to initialize Chrome driver: {e}")
                return []
            
            try:
                # Navigate to Twitter
                driver.get('https://twitter.com/')
                
                # Add cookies if available
                if ENV_TWITTER_AUTH_TOKEN and ENV_TWITTER_CT0:
                    try:
                        driver.add_cookie({'name': 'auth_token', 'value': ENV_TWITTER_AUTH_TOKEN, 'domain': '.twitter.com'})
                        driver.add_cookie({'name': 'ct0', 'value': ENV_TWITTER_CT0, 'domain': '.twitter.com'})
                        logger.debug('Added env cookies to browser session')
                    except Exception as e:
                        logger.debug(f'Could not add cookies: {e}')
                
                # Navigate to search
                search_url = f"https://twitter.com/search?q={quote_plus(query)}&f=live"
                driver.get(search_url)
                
                # Wait for content to load (try up to 10 seconds)
                try:
                    wait = WebDriverWait(driver, 10)
                    wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, 'article')))
                except Exception:
                    logger.debug('Timeout waiting for articles, proceeding with page source')
                
                # Parse with BeautifulSoup
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                articles = soup.find_all('article')
                
                results = []
                for art in articles[:max_tweets]:
                    try:
                        # Tweet text
                        text_el = art.find(attrs={'data-testid': 'tweetText'})
                        if text_el:
                            text = text_el.get_text(separator=' ', strip=True)
                        else:
                            text = art.get_text(separator=' ', strip=True)[:300]
                        
                        # Author
                        author = 'unknown'
                        a_user = art.find('a', href=True)
                        if a_user:
                            href = a_user.get('href', '')
                            if href.startswith('/'):
                                parts = href.split('/')
                                if len(parts) > 1:
                                    author = parts[1]
                        
                        # Tweet ID
                        tweet_id = None
                        link = art.find('a', href=True)
                        if link:
                            href = link.get('href', '')
                            if '/status/' in href:
                                try:
                                    tweet_id = href.split('/status/')[1].split('?')[0]
                                except Exception:
                                    tweet_id = None
                        
                        results.append({
                            'tweet_id': tweet_id or f"selenium_{int(datetime.utcnow().timestamp())}_{len(results)}",
                            'text': text[:500],
                            'author_username': author,
                            'author_name': '',
                            'author_followers': 0,
                            'author_verified': False,
                            'likes_count': 0,
                            'retweets_count': 0,
                            'replies_count': 0,
                            'views_count': 0,
                            'created_at': datetime.utcnow(),
                        })
                    except Exception as e:
                        logger.debug(f'Error parsing article: {e}')
                        continue
                
                logger.info(f"✅ Selenium search returned {len(results)} items for '{query}'")
                return results
                
            except Exception as e:
                logger.error(f"❌ Selenium navigation error: {e}")
                return []
                
        except Exception as e:
            logger.error(f"❌ Selenium search error: {e}")
            return []
        
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception:
                    pass

    
    def extract_data(self, tweet) -> dict:
        """Extract tweet data"""
        try:
            return {
                'tweet_id': str(tweet.id),
                'text': tweet.text,
                'author_username': tweet.user.username,
                'author_name': tweet.user.name,
                'author_followers': tweet.user.followers_count or 0,
                'author_verified': tweet.user.verified or False,
                'likes_count': tweet.favorite_count or 0,
                'retweets_count': tweet.retweet_count or 0,
                'replies_count': tweet.reply_count or 0,
                'views_count': tweet.view_count or 0,
                'created_at': tweet.created_at or datetime.utcnow(),
            }
        except Exception as e:
            logger.error(f"❌ Extract error: {str(e)}")
            return None
    
    def save_to_db(self, raw_data: dict) -> bool:
        """Save tweet ke database"""
        try:
            db = SessionLocal()
            
            # Check duplicate
            existing = db.query(TwitterTweet).filter_by(
                tweet_id=raw_data['tweet_id']
            ).first()
            
            if existing:
                logger.debug(f"⏭️ Duplicate: {raw_data['text'][:50]}...")
                db.close()
                return False
            
            # Detect category
            text_lower = raw_data['text'].lower()
            if any(kw in text_lower for kw in ['pemilu', 'pilpres', 'voting']):
                category = 'pemilu'
            elif any(kw in text_lower for kw in ['partai', 'demokrat', 'pdi', 'golkar']):
                category = 'partai'
            elif any(kw in text_lower for kw in ['dpr', 'parlemen', 'legislasi']):
                category = 'dpr'
            else:
                category = 'kebijakan'
            
            # Detect sentiment
            if any(kw in text_lower for kw in ['bagus', 'baik', 'hebat', 'support']):
                sentiment = 'positive'
            elif any(kw in text_lower for kw in ['buruk', 'jelek', 'tolak', 'kritik']):
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            # Calculate importance
            engagement = (raw_data['likes_count'] + 
                         raw_data['retweets_count'] * 2 + 
                         raw_data['replies_count'])
            importance = min(1.0, engagement / 1000)
            is_viral = 'True' if engagement >= 500 else 'False'
            
            # Create model
            tweet = TwitterTweet(
                tweet_id=raw_data['tweet_id'],
                text=raw_data['text'],
                author_username=raw_data['author_username'],
                author_name=raw_data['author_name'],
                author_followers=raw_data['author_followers'],
                author_verified='True' if raw_data['author_verified'] else 'False',
                likes_count=raw_data['likes_count'],
                retweets_count=raw_data['retweets_count'],
                replies_count=raw_data['replies_count'],
                views_count=raw_data['views_count'],
                category=category,
                sentiment=sentiment,
                importance_score=importance,
                is_viral=is_viral,
                created_at_tweet=raw_data['created_at'],
            )
            
            db.add(tweet)
            db.commit()
            db.close()
            
            logger.info(f"✅ Saved: {raw_data['text'][:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"❌ Save error: {str(e)}")
            db.close()
            return False
    
    async def scrape(self, queries: list, max_per_query: int = 5):
        """Scrape multiple queries"""
        logger.info("="*70)
        logger.info("🕷️ Starting Twitter Scraper...")
        logger.info("="*70)
        total_saved = 0

        # Option A: If bearer token present, use Twitter API v2 (recommended)
        if ENV_TWITTER_BEARER_TOKEN:
            logger.info("Using Twitter API (bearer token) for searching")
            for query in queries:
                logger.info(f"\n[API Query: {query}]")
                results = self.search_via_api(query, max_per_query)
                for raw in results:
                    if self.save_to_db(raw):
                        total_saved += 1

            logger.info("\n" + "="*70)
            logger.info(f"✅ Done! Saved: {total_saved} tweets via API")
            logger.info("="*70)
            return total_saved

        # Option B: Try browser cookies fallback (uses your logged-in browser session)
        logger.info("No bearer token found — trying explicit env cookies, then browser-cookie fallback (requires logged-in browser)")

        # First try explicit cookies provided via environment (.env)
        if ENV_TWITTER_AUTH_TOKEN and ENV_TWITTER_CT0:
            logger.info("Trying explicit env cookies (TWITTER_AUTH_TOKEN/TWITTER_CT0)")
            for query in queries:
                logger.info(f"\n[Env-Cookie Query: {query}]")
                results = self.search_via_env_cookies(query, max_per_query)
                if results:
                    for raw in results:
                        if self.save_to_db(raw):
                            total_saved += 1

        # If nothing saved from env cookies, try browser cookie extraction
        if total_saved == 0:
            for query in queries:
                logger.info(f"\n[Browser Cookie Query: {query}]")
                results = self.search_via_browser_cookies(query, max_per_query)
                if results:
                    for raw in results:
                        if self.save_to_db(raw):
                            total_saved += 1

        if total_saved > 0:
            logger.info("\n" + "="*70)
            logger.info(f"✅ Done! Saved: {total_saved} tweets via browser cookies")
            logger.info("="*70)
            return total_saved

        # Option D: Last fallback - Selenium browser automation (handles Cloudflare JS challenges)
        logger.info("Env/browser cookies returned no results — attempting Selenium (browser automation)...")
        if SELENIUM_AVAILABLE:
            for query in queries:
                logger.info(f"\n[Selenium Query: {query}]")
                results = self.search_via_selenium(query, max_per_query)
                if results:
                    for raw in results:
                        if self.save_to_db(raw):
                            total_saved += 1

        if total_saved > 0:
            logger.info("\n" + "="*70)
            logger.info(f"✅ Done! Saved: {total_saved} tweets via Selenium")
            logger.info("="*70)
            return total_saved

        # Option E: Last resort - interactive login via Twikit
        logger.info("All cookie/Selenium methods returned no results — attempting interactive login via Twikit")
        if not await self.login():
            logger.error("Interactive login failed — cannot proceed")
            return total_saved

        for query in queries:
            logger.info(f"\n[Live Query: {query}]")
            tweets = await self.search_tweets(query, max_per_query)
            if not tweets:
                continue
            for tweet in tweets:
                data = self.extract_data(tweet)
                if data:
                    if self.save_to_db(data):
                        total_saved += 1
        
        logger.info("\n" + "="*70)
        logger.info(f"✅ Done! Saved: {total_saved} tweets")
        logger.info("="*70)
        
        return total_saved


async def main():
    """Main function"""
    # Prefer non-interactive flow:
    # 1) If BEARER token available -> use API
    # 2) Else if explicit env cookies available -> use them
    # 3) Else try browser cookies (reads from installed browser)
    # 4) Else fallback to interactive username/password for Twikit
    TWITTER_USERNAME = ENV_TWITTER_USERNAME
    TWITTER_PASSWORD = ENV_TWITTER_PASSWORD
    
    SEARCH_QUERIES = [
        '#politikIndonesia',
        '#pemilu2024',
        '#DPR',
        'kebijakan pemerintah',
    ]
    
    # Initialize DB
    try:
        from database.connection import init_db
        init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ DB init error: {e}")
        return
    
    # Run scraper
    scraper = TwitterScraper(TWITTER_USERNAME, TWITTER_PASSWORD)
    # If bearer token provided or env cookies present, no interactive input is required.
    await scraper.scrape(SEARCH_QUERIES, max_per_query=3)
    
    # Display results
    logger.info("\n📊 Latest tweets:")
    db = SessionLocal()
    tweets = db.query(TwitterTweet).order_by(
        TwitterTweet.created_at_tweet.desc()
    ).limit(5).all()
    
    for i, t in enumerate(tweets, 1):
        logger.info(f"\n{i}. @{t.author_username}: {t.text[:80]}...")
        logger.info(f"   ❤️ {t.likes_count} | 🔄 {t.retweets_count} | Category: {t.category}")
    
    db.close()


if __name__ == "__main__":
    asyncio.run(main())
