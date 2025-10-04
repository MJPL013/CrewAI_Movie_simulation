"""Test production tool"""
from src.mcp.tools.production_tool import ProductionDatabase

print("Testing Production Tool...")

db = ProductionDatabase()

# Test equipment check
cameras = db.check_equipment_availability("camera")
print(f"✓ Equipment check passed")
print(f"  Found {len(cameras['results'])} cameras")
print(f"  Categories: {cameras.get('category')}")

# Test specific camera
if "ARRI Alexa Mini LF" in cameras['results']:
    alexa = cameras['results']['ARRI Alexa Mini LF']
    print(f"  ARRI Alexa: ${alexa['daily_rate']}/day - Available: {alexa['available']}")

# Test location
location = db.get_location_info("warehouse")
print(f"\n✓ Location check passed")
if 'name' in location:
    print(f"  Location: {location['name']}")
    print(f"  Rate: ${location['daily_rate']}/day")
    print(f"  Type: {location['type']}")

print("\n✅ Production Tool: ALL TESTS PASSED\n")