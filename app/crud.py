from app.database import supabase 
import logging 

logger = logging.getLogger(__name__)

def insert_data(table:str, data):
    try:
        response = supabase.table(table).insert(data).execute()
        logger.info(f"Inserted data into {table}: {len(response.data)} rows")
        return response.data
    except Exception as e:
        logger.error(f"Insert failed for table {table}: {str(e)}")
        raise Exception(f"Insert failed for table {table}: {str(e)}")
    
def update_data(table: str, match, new_data):
    try:
        query = supabase.table(table).update(new_data)
        for col,val in match.items():
            query = query.eq(col,val)
        response = query.execute()
        logger.info(f"Updated {len(response.data)} rows in {table}")
        return response.data
    except Exception as e:
        logger.error(f"Update failed for table {table}: {str(e)}")
        raise Exception(f"Update failed for table {table}: {str(e)}")
    
def get_data(table:str, match: dict=None):
    try:
        query = supabase.table(table).select()
        if match:
            for col,val in match.items():
                query = query.eq(col,val)
        response = query.execute()
        logger.info(f"Fetched {len(response.data)} rows from {table}")
        return response.data
    except Exception as e:
        logger.error(f"Fetch failed for table {table}: {str(e)}")
        raise Exception(f"Fetch failed for table {table}: {str(e)}")

def delete_data(table:str, match):
    try:
        query = supabase.table(table).delete()
        for col,val in match.items():
            query = query.eq(col,val)
        response = query.execute()
        logger.info(f"Deleted {len(response.data)} rows from {table}")
        return response.data
    except Exception as e:
        logger.error(f"Delete failed for table {table}: {str(e)}")
        raise Exception(f"Delete failed for table {table}: {str(e)}")

