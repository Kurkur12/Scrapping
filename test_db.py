"""
Script untuk test koneksi ke MySQL database
"""
import sys
from tools.logger import get_logger

logger = get_logger(__name__)

def test_connection():
    """Test koneksi database"""
    try:
        logger.info("Testing database connection...")
        
        # Import dan test connection
        from database.connection import engine, SessionLocal
        from sqlalchemy import text
        
        # Test 1: Check engine
        logger.info(f"Database URL: {engine.url}")
        
        # Test 2: Execute query dengan text()
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1 as test"))
            row = result.fetchone()
            logger.info(f"✅ Connection successful! Query result: {row}")
        
        # Test 3: Check session
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        logger.info("✅ Session created successfully!")
        
        logger.info("\n" + "="*50)
        logger.info("✅ ALL TESTS PASSED - Database connected!")
        logger.info("="*50)
        return True
        
    except Exception as e:
        logger.error(f"\n❌ CONNECTION FAILED!")
        logger.error(f"Error: {str(e)}")
        logger.error("\nPastikan:")
        logger.error("1. MySQL server sudah running")
        logger.error("2. Kredensial di .env sudah benar")
        logger.error("3. Database sudah ada di MySQL")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
