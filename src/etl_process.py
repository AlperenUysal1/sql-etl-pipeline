import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, SalesRecord
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_USER = os.getenv("DB_USER", "etl_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "etl_password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "etl_db")

DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def extract_data(csv_path: str) -> pd.DataFrame:
    """Extract data from a raw CSV file."""
    print(f"Extracting data from {csv_path}...")
    try:
        df = pd.read_csv(csv_path)
        return df
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return pd.DataFrame()

def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and transform the disparate data sources."""
    print("Transforming and cleaning data...")
    if df.empty:
        return df
    
    # Standardize column names
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
    
    # Handle missing values
    df.fillna({
        'price': 0.0,
        'quantity': 1,
        'product_category': 'Unknown'
    }, inplace=True)
    
    # Convert data types correctly
    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    
    # Calculate derived metrics
    df['total_revenue'] = df['price'] * df['quantity']
    
    # Drop rows where critical fields are NaN after coercion
    df.dropna(subset=['order_id', 'order_date'], inplace=True)
    
    # Remove duplicates
    df.drop_duplicates(subset=['order_id'], keep='first', inplace=True)
    
    return df

def load_data(df: pd.DataFrame, engine):
    """Load the cleaned data into the MySQL Database using SQLAlchemy."""
    print(f"Loading {len(df)} records into the central database...")
    
    # Create tables if they do not exist
    Base.metadata.create_all(engine)
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Convert DataFrame to list of dictionaries for bulk insert
        records = df.to_dict(orient='records')
        
        # Batch insert using SQLAlchemy session
        objects = []
        for record in records:
            obj = SalesRecord(
                order_id=record['order_id'],
                product_name=record.get('product_name', 'Unknown'),
                product_category=record['product_category'],
                price=record['price'],
                quantity=record['quantity'],
                total_revenue=record['total_revenue'],
                order_date=record['order_date']
            )
            objects.append(obj)
            
        session.bulk_save_objects(objects)
        session.commit()
        print("Data load complete and committed to MySQL.")
    except Exception as e:
        session.rollback()
        print(f"Failed to load data to DB: {e}")
    finally:
        session.close()

def main():
    # Setup database connection
    print(f"Connecting to database: {DB_NAME}")
    engine = create_engine(DATABASE_URI)

    # Note: In a real scenario, this path would point to a real data lake or incoming batch file folder
    raw_csv_file = "../data/raw_sales_data.csv"
    
    # Step 1: Extract
    # We will pass a dummy dataframe just to show the pipeline structure if the file doesn't exist
    if os.path.exists(raw_csv_file):
        raw_df = extract_data(raw_csv_file)
    else:
        print("Raw CSV not found. Generating dummy extraction data for demonstration...")
        raw_df = pd.DataFrame({
            "Order ID": ["ORD001", "ORD002", "ORD002", "ORD004", None],
            "Product Name": ["Laptop", "Mouse", "Mouse", None, "Keyboard"],
            "Product Category": ["Electronics", "Accessories", "Accessories", "Furniture", "Accessories"],
            "Price": [1200.50, 25.0, 25.0, None, 45.0],
            "Quantity": [1, 2, 2, 1, None],
            "Order Date": ["2026-01-15", "2026-01-16", "2026-01-16", "Invalid Date", "2026-01-18"]
        })

    # Step 2: Transform
    cleaned_df = transform_data(raw_df)

    # Step 3: Load
    if not cleaned_df.empty:
         load_data(cleaned_df, engine)
    else:
        print("No valid data to load.")

if __name__ == "__main__":
    main()
