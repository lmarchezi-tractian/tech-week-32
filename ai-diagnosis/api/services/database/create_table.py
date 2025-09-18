import os
import psycopg2

# IMPORTANT: Get your database connection URL from your Vercel project's environment variables.
# For local testing, you might need to set this variable in your terminal
# or use a .env file.
DATABASE_URL = os.environ.get('POSTGRES_URL')

if not DATABASE_URL:
    raise Exception("POSTGRES_URL environment variable is not set.")

# The SQL command to create the table, copied from the previous step.
# "IF NOT EXISTS" is added to prevent an error if the table already exists.
CREATE_TABLE_COMMAND = """
CREATE TABLE IF NOT EXISTS sensor_data (
    id UUID PRIMARY KEY,
    asset_id VARCHAR(255),
    company_id UUID,
    sampled_at TIMESTAMPTZ NOT NULL,
    child_number INTEGER,
    configuration_id UUID,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    file_url TEXT,
    parent_id UUID,
    powered BOOLEAN,
    sample_category VARCHAR(100),
    sample_type VARCHAR(100),
    sensor_id VARCHAR(255),
    accel_crest_factor_db_x REAL,
    accel_crest_factor_db_y REAL,
    accel_crest_factor_db_z REAL,
    accel_crest_factor_x REAL,
    accel_crest_factor_y REAL,
    accel_crest_factor_z REAL,
    accel_peak_to_peak_x REAL,
    accel_peak_to_peak_y REAL,
    accel_peak_to_peak_z REAL,
    accel_peak_x REAL,
    accel_peak_y REAL,
    accel_peak_z REAL,
    accel_rms_x REAL,
    accel_rms_y REAL,
    accel_rms_z REAL,
    rms_iso_x REAL,
    rms_iso_y REAL,
    rms_iso_z REAL,
    temperature REAL,
    temperature_accelerometer REAL,
    temperature_thermistor REAL,
    vel_crest_factor_db_x REAL,
    vel_crest_factor_db_y REAL,
    vel_crest_factor_db_z REAL,
    vel_crest_factor_x REAL,
    vel_crest_factor_y REAL,
    vel_crest_factor_z REAL,
    vel_peak_to_peak_x REAL,
    vel_peak_to_peak_y REAL,
    vel_peak_to_peak_z REAL,
    vel_peak_x REAL,
    vel_peak_y REAL,
    vel_peak_z REAL,
    vel_rms_x REAL,
    vel_rms_y REAL,
    vel_rms_z REAL,
    gateway_signal INTEGER
);
"""

def create_table():
    """Connects to the database and creates the sensor_data table."""
    conn = None
    try:
        # Connect to your PostgreSQL database
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        # Execute the CREATE TABLE command
        print("Creating 'sensor_data' table...")
        cur.execute(CREATE_TABLE_COMMAND)
        
        # Commit the changes to the database
        conn.commit()
        print("Table 'sensor_data' created successfully! ✅")
        
        # Close the cursor
        cur.close()
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Error: {error}")
    finally:
        if conn is not None:
            # Close the database connection
            conn.close()

if __name__ == '__main__':
    create_table()