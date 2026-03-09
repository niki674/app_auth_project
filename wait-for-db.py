import time
import psycopg2
import os
import sys
import logging

logger = logging.getLogger(__name__)


def wait_for_db():
    """Ждет пока PostgreSQL запустится"""
    db_url = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/auth_db")

    parts = db_url.replace("postgresql://", "").split("@")
    user_pass = parts[0].split(":")
    host_port_db = parts[1].split("/")
    host_port = host_port_db[0].split(":")

    db_params = {
        "user": user_pass[0],
        "password": user_pass[1],
        "host": host_port[0],
        "port": host_port[1] if len(host_port) > 1 else "5432",
        "database": host_port_db[1]
    }

    logging.info(f"Waiting for PostgreSQL at {db_params['host']}:{db_params['port']}...")

    for i in range(30):
        try:
            conn = psycopg2.connect(**db_params)
            conn.close()
            logging.info("✅ Database is ready!")
            return True
        except psycopg2.OperationalError:
            logging.info(f"Attempt {i + 1}/30: Database not ready...")
            time.sleep(2)

    logger.error("❌ Could not connect to database")
    return False


if __name__ == "__main__":
    if wait_for_db():
        os.system("uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
    else:
        sys.exit(1)
