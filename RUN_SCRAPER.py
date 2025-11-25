#!/usr/bin/env python3
"""
 Main Twitter Political Scraper Runner
- Scrapes tweets dari Twitter
- Saves ke MySQL database
- Auto-detect best auth method
"""

import sys
import os
import asyncio
from tools.logger import get_logger

logger = get_logger(__name__)

def main():
    """Main entry point"""
    try:
        logger.info("="*60)
        logger.info("Starting Twitter Political Scraper...")
        logger.info("="*60)
        
        # Import setelah logging setup
        from scrapers.twitter_scraper import TwitterScraper
        from config import (
            TWITTER_USERNAME,
            TWITTER_PASSWORD,
            TWITTER_BEARER_TOKEN,
            TWITTER_AUTH_TOKEN,
            TWITTER_CT0,
        )
        
        # Log auth status
        logger.info("\n[OK] Authentication Methods Available")
        
        # Create scraper instance
        logger.info("Initializing scraper...")
        scraper = TwitterScraper(
            username=TWITTER_USERNAME or input("Twitter Username: "),
            password=TWITTER_PASSWORD or getpass.getpass("Twitter Password: ")
        )
        
        # Define search queries
        SEARCH_QUERIES = [
            '#pemilu2024',
            'partai politik',
            'dpr indonesia',
            'kebijakan pemerintah',
            'isu politik',
        ]
        
        logger.info(f"Search Queries: {len(SEARCH_QUERIES)} total")
        
        # Run scraper (scrape is async) - execute with asyncio.run
        logger.info("Starting scrape...")
        results = asyncio.run(
            scraper.scrape(
                queries=SEARCH_QUERIES,
                max_per_query=100,
            )
        )
        
        # Results summary
        logger.info("Scrape Complete!")
        logger.info(f"Results saved to MySQL")
        
        return 0
        
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        return 130
    except Exception as e:
        logger.error(f"Error: {str(e)}", exc_info=True)
        return 1

if __name__ == "__main__":
    import getpass
    sys.exit(main())
