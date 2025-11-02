import psycopg2
import json
from urllib.parse import urlparse, unquote
 
# --- Database connection setup ---
DATABASE_URL = "postgresql://rag_user:mhada-chatbot@10.20.0.28:5432/mhada_app_final_db_v2"
 
def extract_document_ids_with_data():
    """
    Extract document_ids from the lease_data table where extracted_data is not empty.
    Filters out records where extracted_data is NULL or equals '{}' (empty JSON object).
    """
    # Parse database URL
    url_parts = urlparse(DATABASE_URL)
    DB_HOST = url_parts.hostname
    DB_NAME = url_parts.path[1:]
    DB_USER = url_parts.username
    DB_PASSWORD = unquote(url_parts.password) if url_parts.password else ""
    DB_PORT = url_parts.port
   
    try:
        # Connect to database
        print("Connecting to database...")
        conn = psycopg2.connect(
            host=DB_HOST,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
            sslmode="disable"
        )
       
        # Execute query with filter for non-empty extracted_data
        print("Fetching document_ids where extracted_data is not empty...")
        with conn.cursor() as cur:
            # Filter where extracted_data is not NULL and not equal to empty JSON object
            query = """
                SELECT document_id
                FROM lease_data
                WHERE extracted_data IS NOT NULL
                  AND extracted_data::text != '{}'
                ORDER BY document_id
            """
            cur.execute(query)
            rows = cur.fetchall()
           
            # Extract document_ids from result tuples
            document_ids = [row[0] for row in rows]
       
        conn.close()
       
        # Create output JSON structure
        output = {
            "total_count": len(document_ids),
            "document_ids": document_ids
        }
       
        # Print JSON output
        print("\n" + "="*50)
        print("DOCUMENT IDs WITH NON-EMPTY extracted_data")
        print("="*50)
        print(json.dumps(output, indent=2, ensure_ascii=False))
        print("="*50)
       
        # Save to file
        output_file = "lease_document_ids_with_data.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        print(f"\nOutput saved to: {output_file}")
       
        return output
       
    except psycopg2.Error as e:
        print(f"Database error: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None
 
if __name__ == "__main__":
    extract_document_ids_with_data()
 
 
 