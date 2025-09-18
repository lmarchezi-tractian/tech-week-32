from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, UUID, func
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from .base import Base


class SensorData(Base):
    __tablename__ = "sensor_data"

    # Primary key and metadata
    id = Column(PostgreSQLUUID(as_uuid=True), primary_key=True)
    asset_id = Column(String(255))
    company_id = Column(PostgreSQLUUID(as_uuid=True))
    sampled_at = Column(DateTime(timezone=True), nullable=False)
    child_number = Column(Integer)
    configuration_id = Column(PostgreSQLUUID(as_uuid=True))
    created_at = Column(DateTime(timezone=True), default=func.now())
    file_url = Column(String)
    parent_id = Column(PostgreSQLUUID(as_uuid=True))
    powered = Column(Boolean)
    sample_category = Column(String(100))
    sample_type = Column(String(100))
    sensor_id = Column(String(255))

    # Acceleration measurements
    accel_peak_x = Column(Float) # G-force >16
    accel_peak_y = Column(Float)
    accel_peak_z = Column(Float)


    # ISO RMS measurements
    rms_iso_x = Column(Float)
    rms_iso_y = Column(Float)
    rms_iso_z = Column(Float)

    # Temperature measurements
    temperature = Column(Float) # asset temperature > 120 C
    temperature_accelerometer = Column(Float) # environment temperature > 90 C

    # Velocity measurements
    vel_crest_factor_db_x = Column(Float)
    vel_crest_factor_db_y = Column(Float)
    vel_crest_factor_db_z = Column(Float)
    vel_crest_factor_x = Column(Float)
    vel_crest_factor_y = Column(Float)
    vel_crest_factor_z = Column(Float)
    vel_peak_to_peak_x = Column(Float)
    vel_peak_to_peak_y = Column(Float)
    vel_peak_to_peak_z = Column(Float)
    vel_peak_x = Column(Float)
    vel_peak_y = Column(Float)
    vel_peak_z = Column(Float)
    vel_rms_x = Column(Float)
    vel_rms_y = Column(Float)
    vel_rms_z = Column(Float)

    # Gateway signal
    gateway_signal = Column(Integer) # < -85 dBm WEAK 

    def __repr__(self):
        return f"<SensorData(id={self.id}, sensor_id='{self.sensor_id}', sampled_at='{self.sampled_at}')>"
