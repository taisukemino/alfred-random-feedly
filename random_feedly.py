#!/usr/bin/env python3

import json
import os
import random
import sys
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

def load_dotenv():
    """Load environment variables from .env file"""
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    if line.startswith('export '):
                        line = line[7:]
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip().strip('"\'')

load_dotenv()

CACHE_FILE = os.path.expanduser("~/.alfred_random_feedly_cache.json")
CACHE_DURATION = 300

class FeedlyManager:
    def __init__(self):
        self.feedly_token = os.getenv("FEEDLY_TOKEN")

    def get_feedly_articles(self):
        """Fetch recent articles from Feedly feeds"""
        if not self.feedly_token:
            return []

        try:
            subscriptions_url = "https://cloud.feedly.com/v3/subscriptions"
            req = urllib.request.Request(subscriptions_url)
            req.add_header("Authorization", f"Bearer {self.feedly_token}")

            with urllib.request.urlopen(req, timeout=10) as response:
                subscriptions_data = json.loads(response.read().decode())

            articles = []
            for subscription in subscriptions_data[:10]:  # More feeds for dedicated service
                feed_id = subscription["id"]
                stream_url = "https://cloud.feedly.com/v3/streams/contents"
                params = {"streamId": feed_id, "count": 10}

                url = f"{stream_url}?{urllib.parse.urlencode(params)}"
                req = urllib.request.Request(url)
                req.add_header("Authorization", f"Bearer {self.feedly_token}")

                try:
                    with urllib.request.urlopen(req, timeout=10) as response:
                        feed_data = json.loads(response.read().decode())

                    for item in feed_data.get("items", []):
                        title = item.get("title", "Untitled")
                        url = item.get("canonicalUrl") or item.get("alternate", [{}])[0].get("href", "")

                        if url:
                            articles.append({"title": title, "url": url, "source": "Feedly"})
                except Exception:
                    continue

            return articles

        except Exception as e:
            self.log_error(f"Feedly error: {str(e)}")
            return []

    def get_feedly_saved_articles(self):
        """Fetch saved for later articles from Feedly"""
        if not self.feedly_token:
            return []

        try:
            profile_url = "https://cloud.feedly.com/v3/profile"
            req = urllib.request.Request(profile_url)
            req.add_header("Authorization", f"Bearer {self.feedly_token}")

            with urllib.request.urlopen(req, timeout=10) as response:
                profile = json.loads(response.read().decode())

            user_id = profile["id"]
            saved_stream_id = f"user/{user_id}/tag/global.saved"
            stream_url = "https://cloud.feedly.com/v3/streams/contents"
            params = {"streamId": saved_stream_id, "count": 100}  # More saved articles

            url = f"{stream_url}?{urllib.parse.urlencode(params)}"
            req = urllib.request.Request(url)
            req.add_header("Authorization", f"Bearer {self.feedly_token}")

            with urllib.request.urlopen(req, timeout=10) as response:
                saved_data = json.loads(response.read().decode())

            articles = []
            for item in saved_data.get("items", []):
                title = item.get("title", "Untitled")
                url = item.get("canonicalUrl") or item.get("alternate", [{}])[0].get("href", "")

                if url:
                    articles.append({"title": title, "url": url, "source": "Feedly Saved"})

            return articles

        except Exception as e:
            self.log_error(f"Feedly Saved error: {str(e)}")
            return []

    def load_cache(self):
        """Load cached articles if still valid"""
        try:
            if os.path.exists(CACHE_FILE):
                with open(CACHE_FILE, "r") as f:
                    cache_data = json.load(f)

                cache_time = datetime.fromisoformat(cache_data.get("timestamp", ""))
                if datetime.now() - cache_time < timedelta(seconds=CACHE_DURATION):
                    return cache_data.get("articles", [])
        except Exception:
            pass
        return None

    def save_cache(self, articles):
        """Save articles to cache"""
        try:
            cache_data = {"timestamp": datetime.now().isoformat(), "articles": articles}
            with open(CACHE_FILE, "w") as f:
                json.dump(cache_data, f)
        except Exception as e:
            self.log_error(f"Cache save error: {str(e)}")

    def get_all_articles(self, force_refresh=False):
        """Get all articles from Feedly sources"""
        if not force_refresh:
            cached_articles = self.load_cache()
            if cached_articles:
                return cached_articles

        articles = []
        articles.extend(self.get_feedly_articles())
        articles.extend(self.get_feedly_saved_articles())

        if articles:
            self.save_cache(articles)

        return articles

    def filter_articles(self, articles, source_filter=None):
        """Filter articles by source"""
        if not source_filter:
            return articles

        source_filter = source_filter.lower()
        if source_filter in ["feeds", "feed"]:
            return [a for a in articles if a["source"] == "Feedly"]
        elif source_filter in ["saved", "later"]:
            return [a for a in articles if a["source"] == "Feedly Saved"]

        return articles

    def log_error(self, message):
        """Log error messages"""
        try:
            log_file = os.path.expanduser("~/.alfred_random_feedly.log")
            with open(log_file, "a") as f:
                f.write(f"{datetime.now().isoformat()}: {message}\n")
        except Exception:
            pass

def main():
    """Select and output one random Feedly article URL"""
    query = sys.argv[1] if len(sys.argv) > 1 else ""
    
    feedly_manager = FeedlyManager()
    
    # Parse for source filtering
    parts = query.lower().split()
    source_filter = None
    
    for part in parts:
        if part in ["feeds", "feed", "saved", "later"]:
            source_filter = part
            break
    
    # Get articles and filter
    articles = feedly_manager.get_all_articles()
    articles = feedly_manager.filter_articles(articles, source_filter)
    
    # Pick one random article and output the URL
    if articles:
        random_article = random.choice(articles)
        print(random_article["url"])
    else:
        print("No articles found")

if __name__ == "__main__":
    main()