"""Initialize ETL tools in database"""
import sys
sys.path.insert(0, '.')

from app.db.session import SessionLocal, init_db
from app.db.models import ToolProfile
from app.core.logger import logger

TOOLS = [
    {
        "name": "apache_airflow",
        "display_name": "Apache Airflow",
        "base_url": "https://airflow.apache.org",
        "documentation_url": "https://airflow.apache.org/docs/apache-airflow/stable/",
        "category": "hybrid"
    },
    {
        "name": "aws_glue",
        "display_name": "AWS Glue",
        "base_url": "https://aws.amazon.com/glue/",
        "documentation_url": "https://docs.aws.amazon.com/glue/",
        "category": "batch"
    },
    {
        "name": "talend",
        "display_name": "Talend",
        "base_url": "https://www.talend.com/",
        "documentation_url": "https://help.talend.com/",
        "category": "hybrid"
    },
    {
        "name": "fivetran",
        "display_name": "Fivetran",
        "base_url": "https://www.fivetran.com/",
        "documentation_url": "https://fivetran.com/docs/",
        "category": "streaming"
    },
    {
        "name": "matillion",
        "display_name": "Matillion",
        "base_url": "https://www.matillion.com/",
        "documentation_url": "https://matilliondocs.zendesk.com/",
        "category": "batch"
    },
    {
        "name": "informatica",
        "display_name": "Informatica PowerCenter",
        "base_url": "https://www.informatica.com/",
        "documentation_url": "https://docs.informatica.com/",
        "category": "hybrid"
    }
]

def init_tools():
    """Initialize tools in database"""
    try:
        # Initialize database
        init_db()
        logger.info("Database initialized")
        
        db = SessionLocal()
        
        # Check existing tools
        existing = db.query(ToolProfile).count()
        if existing > 0:
            logger.info(f"Database already has {existing} tools")
            db.close()
            return
        
        # Add tools
        for tool in TOOLS:
            tp = ToolProfile(**tool, is_active=True)
            db.add(tp)
        
        db.commit()
        logger.info(f"Initialized {len(TOOLS)} tools")
        
        # Verify
        count = db.query(ToolProfile).count()
        logger.info(f"Verified: {count} tools in database")
        
        db.close()
        
    except Exception as e:
        logger.error(f"Error initializing tools: {e}")
        raise

if __name__ == "__main__":
    print("Initializing ETL tools...")
    init_tools()
    print("Done")
