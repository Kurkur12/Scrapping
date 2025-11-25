import requests
from config import TWITTER_AUTH_TOKEN, TWITTER_CT0


def check_env_cookies():
    print("Checking TWITTER_AUTH_TOKEN / TWITTER_CT0 in environment...")
    if not TWITTER_AUTH_TOKEN or not TWITTER_CT0:
        print("- TWITTER_AUTH_TOKEN or TWITTER_CT0 not set. Please add them to your local .env file.")
        return 2

    session = requests.Session()
    session.cookies.set('auth_token', TWITTER_AUTH_TOKEN, domain='.twitter.com')
    session.cookies.set('ct0', TWITTER_CT0, domain='.twitter.com')
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                      '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'x-csrf-token': TWITTER_CT0,
        'Referer': 'https://mobile.twitter.com/',
        'Accept-Language': 'en-US,en;q=0.9,id;q=0.8'
    })

    try:
        r = session.get('https://mobile.twitter.com/home', timeout=10)
        print(f"GET /home => HTTP {r.status_code}")
        if r.status_code == 200:
            print("- Session looks valid (200). You should be able to use cookie-based scraping.")
            return 0
        else:
            print("- Non-200 status. Cloudflare or other block may be active. Try Selenium or API token.")
            return 1
    except Exception as e:
        print(f"- Request error: {e}")
        return 1


if __name__ == '__main__':
    exit(check_env_cookies())
