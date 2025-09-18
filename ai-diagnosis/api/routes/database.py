from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from services.database.database import get_db
from services.database.models import SensorData

router = APIRouter(prefix="/sensors", tags=["Database & Sensors"])


class SensorDataResponse(BaseModel):
    id: str
    asset_id: Optional[str]
    sensor_id: Optional[str]
    sampled_at: datetime
    created_at: Optional[datetime]
    temperature: Optional[float]
    temperature_accelerometer: Optional[float]
    accel_peak_x: Optional[float]
    accel_peak_y: Optional[float]
    accel_peak_z: Optional[float]
    gateway_signal: Optional[int]
    powered: Optional[bool]
    
    class Config:
        from_attributes = True


class SensorAlertsResponse(BaseModel):
    sensor_id: Optional[str]
    alert_type: str
    value: float
    threshold: float
    severity: str
    sampled_at: datetime


@router.get("/data", response_model=List[SensorDataResponse])
def get_sensor_data(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    sensor_id: Optional[str] = Query(None, description="Filter by sensor ID"),
    asset_id: Optional[str] = Query(None, description="Filter by asset ID"),
    db: Session = Depends(get_db)
):
    """Get sensor data with optional filtering and pagination"""
    query = db.query(SensorData)
    
    if sensor_id:
        query = query.filter(SensorData.sensor_id == sensor_id)
    if asset_id:
        query = query.filter(SensorData.asset_id == asset_id)
    
    # Order by most recent first
    query = query.order_by(SensorData.sampled_at.desc())
    
    # Apply pagination
    results = query.offset(skip).limit(limit).all()
    
    return results


@router.get("/data/count")
def get_sensor_data_count(
    sensor_id: Optional[str] = Query(None, description="Filter by sensor ID"),
    asset_id: Optional[str] = Query(None, description="Filter by asset ID"),
    db: Session = Depends(get_db)
):
    """Get count of sensor data records with optional filtering"""
    query = db.query(SensorData)
    
    if sensor_id:
        query = query.filter(SensorData.sensor_id == sensor_id)
    if asset_id:
        query = query.filter(SensorData.asset_id == asset_id)
    
    total_count = query.count()
    
    return {"total_count": total_count}


@router.get("/alerts", response_model=List[SensorAlertsResponse])
def get_sensor_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    severity: Optional[str] = Query(None, description="Filter by severity: critical, warning"),
    db: Session = Depends(get_db)
):
    """Get sensor alerts based on threshold violations
    
    Alerts are generated based on the following thresholds:
    - Asset Temperature > 120°C (Critical)
    - Environment Temperature > 90°C (Warning)
    - G-force X-axis > 16G (Critical)
    - Gateway Signal < -85 dBm (Warning)
    """
    alerts = []
    
    # Query for potential alerts based on your defined thresholds
    query = db.query(SensorData).order_by(SensorData.sampled_at.desc())
    results = query.offset(skip).limit(limit).all()
    
    for sensor in results:
        # Temperature alerts (asset temperature > 120 C)
        if sensor.temperature and sensor.temperature > 120:
            alerts.append(SensorAlertsResponse(
                sensor_id=sensor.sensor_id,
                alert_type="High Asset Temperature",
                value=sensor.temperature,
                threshold=120.0,
                severity="critical",
                sampled_at=sensor.sampled_at
            ))
        
        # Environment temperature alerts (> 90 C)
        if sensor.temperature_accelerometer and sensor.temperature_accelerometer > 90:
            alerts.append(SensorAlertsResponse(
                sensor_id=sensor.sensor_id,
                alert_type="High Environment Temperature",
                value=sensor.temperature_accelerometer,
                threshold=90.0,
                severity="warning",
                sampled_at=sensor.sampled_at
            ))
        
        # High G-force alerts (> 16 G)
        if sensor.accel_peak_x and sensor.accel_peak_x > 16:
            alerts.append(SensorAlertsResponse(
                sensor_id=sensor.sensor_id,
                alert_type="High G-force X-axis",
                value=sensor.accel_peak_x,
                threshold=16.0,
                severity="critical",
                sampled_at=sensor.sampled_at
            ))
        
        # Weak gateway signal alerts (< -85 dBm)
        if sensor.gateway_signal and sensor.gateway_signal < -85:
            alerts.append(SensorAlertsResponse(
                sensor_id=sensor.sensor_id,
                alert_type="Weak Gateway Signal",
                value=sensor.gateway_signal,
                threshold=-85.0,
                severity="warning",
                sampled_at=sensor.sampled_at
            ))
    
    # Filter by severity if requested
    if severity:
        alerts = [alert for alert in alerts if alert.severity == severity]
    
    return alerts


@router.get("/{sensor_id}/data", response_model=List[SensorDataResponse])
def get_sensor_data_by_id(
    sensor_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get sensor data for a specific sensor ID"""
    results = db.query(SensorData).filter(
        SensorData.sensor_id == sensor_id
    ).order_by(SensorData.sampled_at.desc()).offset(skip).limit(limit).all()
    
    if not results:
        raise HTTPException(status_code=404, detail=f"No data found for sensor_id: {sensor_id}")
    
    return results


@router.get("/recent", response_model=List[SensorDataResponse])
def get_recent_sensor_data(
    hours: int = Query(24, ge=1, le=168, description="Number of hours to look back (max 7 days)"),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get recent sensor data from the last N hours"""
    time_threshold = datetime.utcnow() - timedelta(hours=hours)
    
    results = db.query(SensorData).filter(
        SensorData.sampled_at >= time_threshold
    ).order_by(SensorData.sampled_at.desc()).limit(limit).all()
    
    return results


@router.get("/stats")
def get_sensor_stats(db: Session = Depends(get_db)):
    """Get basic statistics about sensor data"""
    total_records = db.query(SensorData).count()
    unique_sensors = db.query(SensorData.sensor_id).distinct().count()
    unique_assets = db.query(SensorData.asset_id).distinct().count()
    
    # Get date range
    oldest = db.query(SensorData.sampled_at).order_by(SensorData.sampled_at.asc()).first()
    newest = db.query(SensorData.sampled_at).order_by(SensorData.sampled_at.desc()).first()
    
    return {
        "total_records": total_records,
        "unique_sensors": unique_sensors,
        "unique_assets": unique_assets,
        "date_range": {
            "oldest": oldest[0] if oldest else None,
            "newest": newest[0] if newest else None
        }
    }
