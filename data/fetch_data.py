"""
USGS Earthquake Data Fetcher

This module fetches earthquake data from the USGS Earthquake Hazards Program API.
API Documentation: https://earthquake.usgs.gov/fdsnws/event/1/
"""

import requests
import pandas as pd
import time
from datetime import datetime, timedelta
from typing import Optional


# USGS API endpoint
USGS_API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

# Retry configuration
MAX_RETRIES = 5
RETRY_DELAY = 3  # seconds


def fetch_earthquake_data_chunk(
    start_date: str,
    end_date: str,
    min_magnitude: float = 0.0,
    max_magnitude: float = 10.0,
    min_latitude: Optional[float] = None,
    max_latitude: Optional[float] = None,
    min_longitude: Optional[float] = None,
    max_longitude: Optional[float] = None,
) -> pd.DataFrame:
    """
    Fetch a single chunk of earthquake data from USGS API.
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        min_magnitude: Minimum magnitude filter
        max_magnitude: Maximum magnitude filter
        min_latitude: Minimum latitude for bounding box
        max_latitude: Maximum latitude for bounding box
        min_longitude: Minimum longitude for bounding box
        max_longitude: Maximum longitude for bounding box
        
    Returns:
        DataFrame with columns: time, latitude, longitude, magnitude, depth
    """
    # Build API parameters
    params = {
        "format": "geojson",
        "starttime": start_date,
        "endtime": end_date,
        "minmagnitude": min_magnitude,
        "maxmagnitude": max_magnitude,
        "orderby": "time-asc",
        "limit": 20000,  # USGS limit
    }
    
    # Add optional bounding box parameters
    if min_latitude is not None:
        params["minlatitude"] = min_latitude
    if max_latitude is not None:
        params["maxlatitude"] = max_latitude
    if min_longitude is not None:
        params["minlongitude"] = min_longitude
    if max_longitude is not None:
        params["maxlongitude"] = max_longitude
    
    # Make API request with retry logic
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(USGS_API_URL, params=params, timeout=60)
            response.raise_for_status()
            
            data = response.json()
            features = data.get("features", [])
            
            if len(features) == 0:
                return pd.DataFrame(columns=["time", "latitude", "longitude", "magnitude", "depth"])
            
            # Parse GeoJSON features into DataFrame
            records = []
            for feature in features:
                props = feature["properties"]
                coords = feature["geometry"]["coordinates"]
                
                records.append({
                    "time": pd.to_datetime(props["time"], unit="ms"),
                    "latitude": coords[1],
                    "longitude": coords[0],
                    "magnitude": props.get("mag", 0.0) or 0.0,
                    "depth": coords[2] if len(coords) > 2 else 0.0,
                })
            
            df = pd.DataFrame(records)
            return df
            
        except (requests.exceptions.RequestException, requests.exceptions.Timeout) as e:
            wait_time = RETRY_DELAY * (2 ** attempt)
            print(f"    Attempt {attempt + 1}/{MAX_RETRIES} failed: {type(e).__name__}")
            if attempt < MAX_RETRIES - 1:
                print(f"    Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise Exception(f"Failed to fetch data after {MAX_RETRIES} attempts: {e}")
    
    return pd.DataFrame(columns=["time", "latitude", "longitude", "magnitude", "depth"])


def fetch_earthquake_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    min_magnitude: float = 0.0,
    max_magnitude: float = 10.0,
    min_latitude: Optional[float] = None,
    max_latitude: Optional[float] = None,
    min_longitude: Optional[float] = None,
    max_longitude: Optional[float] = None,
) -> pd.DataFrame:
    """
    Fetch earthquake data from USGS API in monthly chunks to avoid timeouts.
    
    Args:
        start_date: Start date in YYYY-MM-DD format (default: 1 year ago)
        end_date: End date in YYYY-MM-DD format (default: today)
        min_magnitude: Minimum magnitude filter
        max_magnitude: Maximum magnitude filter
        min_latitude: Minimum latitude for bounding box
        max_latitude: Maximum latitude for bounding box
        min_longitude: Minimum longitude for bounding box
        max_longitude: Maximum longitude for bounding box
        
    Returns:
        DataFrame with columns: time, latitude, longitude, magnitude, depth
    """
    # Set default date range (1 year of data)
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
    
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    
    print(f"Fetching earthquake data from {start_date} to {end_date}...")
    
    # Fetch in monthly chunks to avoid API timeouts
    all_dfs = []
    current_start = start_dt
    chunk_num = 0
    
    while current_start < end_dt:
        chunk_num += 1
        # Each chunk is 30 days
        current_end = min(current_start + timedelta(days=30), end_dt)
        
        chunk_start_str = current_start.strftime("%Y-%m-%d")
        chunk_end_str = current_end.strftime("%Y-%m-%d")
        
        print(f"  Chunk {chunk_num}: {chunk_start_str} to {chunk_end_str}...", end=" ")
        
        try:
            chunk_df = fetch_earthquake_data_chunk(
                start_date=chunk_start_str,
                end_date=chunk_end_str,
                min_magnitude=min_magnitude,
                max_magnitude=max_magnitude,
                min_latitude=min_latitude,
                max_latitude=max_latitude,
                min_longitude=min_longitude,
                max_longitude=max_longitude,
            )
            
            if not chunk_df.empty:
                all_dfs.append(chunk_df)
                print(f"fetched {len(chunk_df)} records")
            else:
                print("no data")
                
        except Exception as e:
            print(f"ERROR: {e}")
            raise
        
        current_start = current_end
        
        # Small delay between chunks to be nice to the API
        time.sleep(0.5)
    
    if not all_dfs:
        print("No earthquake data retrieved!")
        return pd.DataFrame(columns=["time", "latitude", "longitude", "magnitude", "depth"])
    
    # Combine all chunks
    df = pd.concat(all_dfs, ignore_index=True)
    df = df.sort_values("time").reset_index(drop=True)
    
    print(f"Total: Retrieved {len(df)} earthquake records")
    
    return df


def fetch_data_for_location(
    latitude: float,
    longitude: float,
    days: int = 35,
    radius_degrees: float = 5.0,
) -> pd.DataFrame:
    """
    Fetch earthquake data for a specific location within a bounding box.
    Only returns real data from the specified region - no global fallback.
    
    Args:
        latitude: Center latitude
        longitude: Center longitude
        days: Number of days to fetch (default: 35)
        radius_degrees: Radius in degrees for bounding box (default: 5.0)
        
    Returns:
        DataFrame with earthquake data for the region (may be empty if no earthquakes)
    """
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    
    print(f"Fetching earthquakes for lat={latitude}, lon={longitude}, radius={radius_degrees}°...")
    
    # Fetch data with the specified radius - include ALL magnitudes
    df = fetch_earthquake_data(
        start_date=start_date,
        end_date=end_date,
        min_magnitude=0.0,  # Include even tiny earthquakes
        min_latitude=max(-90, latitude - radius_degrees),
        max_latitude=min(90, latitude + radius_degrees),
        min_longitude=max(-180, longitude - radius_degrees),
        max_longitude=min(180, longitude + radius_degrees),
    )
    
    print(f"  Found {len(df)} earthquakes in the region over {days} days")
    
    # If still not enough for a LSTM sequence, try larger radius (10 degrees)
    if len(df) < 30:
        larger_radius = 10.0
        print(f"  Trying larger radius ({larger_radius} degrees)...")
        
        df = fetch_earthquake_data(
            start_date=start_date,
            end_date=end_date,
            min_magnitude=0.0,
            min_latitude=max(-90, latitude - larger_radius),
            max_latitude=min(90, latitude + larger_radius),
            min_longitude=max(-180, longitude - larger_radius),
            max_longitude=min(180, longitude + larger_radius),
        )
        print(f"  Found {len(df)} earthquakes with larger radius")
    
    # Return whatever we found - the API will handle "insufficient data" case honestly
    return df


def fetch_diverse_training_data(days: int = 365) -> pd.DataFrame:
    """
    Fetch training data from a diverse set of regions covering all seismic activity levels.
    This ensures the model learns to distinguish between active and quiet zones.
    
    Regions covered:
    - High Activity (Ring of Fire): Japan, Chile, Alaska, NZ, Indonesia, California
    - Moderate Activity: Turkey, Greece, Italy, Iran, Himalayas
    - Low/Background Activity: UK, East Coast USA, Australia, Brazil, Russia
    """
    # Comprehensive list of regions to approximate "global" coverage
    regions = [
        # --- HIGH ACTIVITY (Ring of Fire) ---
        {"name": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503},
        {"name": "Santiago, Chile", "lat": -33.4489, "lon": -70.6693},
        {"name": "Anchorage, Alaska", "lat": 61.2181, "lon": -149.9003},
        {"name": "Wellington, NZ", "lat": -41.2865, "lon": 174.7762},
        {"name": "Jakarta, Indonesia", "lat": -6.2088, "lon": 106.8456},
        {"name": "San Francisco, USA", "lat": 37.7749, "lon": -122.4194},
        {"name": "Lima, Peru", "lat": -12.0464, "lon": -77.0428},
        {"name": "Mexico City, Mexico", "lat": 19.4326, "lon": -99.1332},
        {"name": "Manila, Philippines", "lat": 14.5995, "lon": 120.9842},
        {"name": "Taipei, Taiwan", "lat": 25.0330, "lon": 121.5654},
        
        # --- MODERATE ACTIVITY (Alpine-Himalayan) ---
        {"name": "Istanbul, Turkey", "lat": 41.0082, "lon": 28.9784},
        {"name": "Athens, Greece", "lat": 37.9838, "lon": 23.7275},
        {"name": "Kathmandu, Nepal", "lat": 27.7172, "lon": 85.3240},
        {"name": "Tehran, Iran", "lat": 35.6892, "lon": 51.3890},
        {"name": "Rome, Italy", "lat": 41.9028, "lon": 12.4964},
        
        # --- LOW / BACKGROUND ACTIVITY (Stable Cratons) ---
        # Crucial for teaching the model what "safe" looks like
        {"name": "London, UK", "lat": 51.5074, "lon": -0.1278},
        {"name": "New York, USA", "lat": 40.7128, "lon": -74.0060},
        {"name": "Sydney, Australia", "lat": -33.8688, "lon": 151.2093},
        {"name": "Brasilia, Brazil", "lat": -15.8267, "lon": -47.9218},
        {"name": "Moscow, Russia", "lat": 55.7558, "lon": 37.6173},
        {"name": "Paris, France", "lat": 48.8566, "lon": 2.3522},
        {"name": "Cairo, Egypt", "lat": 30.0444, "lon": 31.2357},
    ]
    
    print(f"Fetching training data from {len(regions)} diverse global regions...")
    all_dfs = []
    
    for region in regions:
        print(f"  Processing {region['name']}...")
        # Use the location-specific fetcher for each region
        # using a consistent radius (e.g. 5 degrees) ensuring we capture local patterns
        df = fetch_data_for_location(
            latitude=region["lat"],
            longitude=region["lon"],
            days=days,
            radius_degrees=5.0
        )
        
        # Add a region identifier (optional, mostly for debugging)
        df["region"] = region["name"]
        
        if not df.empty:
            all_dfs.append(df)
            
    if not all_dfs:
        print("Warning: No data found for any region!")
        return pd.DataFrame(columns=["time", "latitude", "longitude", "magnitude", "depth", "region"])
        
    # Combine all regional data
    # Note: We don't sort by time globally, we keep regions grouped or just concat
    # Ideally for LSTM training, we process each region as a separate sequence block,
    # but concatenating them is a reasonable approximation if we handle boundaries.
    combined_df = pd.concat(all_dfs, ignore_index=True)
    
    # Drop duplicates just in case regions overlap
    combined_df = combined_df.drop_duplicates(subset=['time', 'latitude', 'longitude'])
    
    print(f"Total Combined Records: {len(combined_df)}")
    return combined_df


if __name__ == "__main__":
    # Test the data fetcher with a smaller date range
    print("Testing USGS data fetcher...")
    df = fetch_global_training_data(days=60)
    print(f"\nDataFrame shape: {df.shape}")
    print(f"\nColumn dtypes:\n{df.dtypes}")
    print(f"\nFirst 5 rows:\n{df.head()}")
    print(f"\nMagnitude statistics:\n{df['magnitude'].describe()}")
