import time
import random
import json
import boto3
import subprocess
import os
from datetime import datetime

# Load AWS IoT Configuration from JSON file
def load_aws_config():
    """Load AWS IoT configuration from aws-iot-config.json"""
    config_file = "aws-iot-config.json"
    try:
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
            print(f"✅ Loaded configuration from {config_file}")
            return config
        else:
            print(f"⚠️  Configuration file {config_file} not found, using defaults")
            return None
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        return None

# Load configuration
AWS_CONFIG = load_aws_config()

if AWS_CONFIG:
    AWS_IOT_ENDPOINT = AWS_CONFIG.get("endpoint")
    DEVICE_ID = AWS_CONFIG.get("client_id", "thanay-fog-iot-food-beverage-device")
    THING_NAME = AWS_CONFIG.get("thing_name", "EdgeDevice001")
    TOPICS = AWS_CONFIG.get("topics", {})
else:
    # Fallback to automatic detection
    def get_aws_iot_endpoint():
        """Automatically get AWS IoT endpoint"""
        try:
            result = subprocess.run(['aws', 'iot', 'describe-endpoint', '--endpoint-type', 'iot:Data-ATS'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                endpoint_info = json.loads(result.stdout)
                return endpoint_info['endpointAddress']
            else:
                print(f"❌ Error getting endpoint: {result.stderr}")
                return None
        except Exception as e:
            print(f"❌ Could not get AWS IoT endpoint: {e}")
            return None

    AWS_IOT_ENDPOINT = get_aws_iot_endpoint()
    DEVICE_ID = "thanay-fog-iot-food-beverage-device"
    THING_NAME = "EdgeDevice001"
    TOPICS = {
        "edge_preprocessed": f"thanay/food-beverage/edge/{THING_NAME}/sensor-data",
        "fog_anomalies": f"thanay/food-beverage/fog/{THING_NAME}/predictive-maintenance",
        "cloud_ml": f"thanay/food-beverage/cloud/{THING_NAME}/ml-analysis",
        "actuator_responses": f"thanay/food-beverage/actuators/{THING_NAME}/responses"
    }

# Initialize AWS IoT client
if AWS_IOT_ENDPOINT:
    iot_client = boto3.client('iot-data', endpoint_url=f'https://{AWS_IOT_ENDPOINT}')
    print(f"✅ Connected to AWS IoT Endpoint: {AWS_IOT_ENDPOINT}")
    print(f"🔧 Device: {DEVICE_ID} | Thing: {THING_NAME}")
else:
    print("❌ Could not initialize AWS IoT client. Please check your AWS configuration.")
    iot_client = None

# ========= Simulated IoT Sensor Data for Food & Beverage Manufacturing =========
def generate_food_beverage_sensor_data():
    """Generate sensor data matching the iFogSim Food & Beverage Manufacturing sensors"""
    return {
        "AMBIENT_TEMPERATURE": round(random.uniform(15.0, 35.0), 2),  # Factory temperature (°C)
        "HUMIDITY": round(random.uniform(40.0, 80.0), 2),             # Humidity for food safety (%)
        "VIBRATION": round(random.uniform(0.0, 8.0), 3),             # Equipment vibration (m/s²)
        "MOTOR_CURRENT": round(random.uniform(5.0, 25.0), 2),        # Motor current (Amperes)
        "CONVEYOR_LOAD": round(random.uniform(50.0, 500.0), 2),      # Conveyor belt load (kg)
        "FLOW_RATE": round(random.uniform(10.0, 100.0), 2),          # Liquid flow rate (L/min)
        "timestamp": datetime.utcnow().isoformat(),
        "sensor_transmission_time": 3.0  # From Java SENSOR_TRANSMISSION_TIME
    }

# Simulate edge preprocessing (biometricModule in Java)
def preprocess_food_beverage_data(raw_data):
    """Simulate data preprocessing at edge device for Food & Beverage Manufacturing"""
    processed = {
        "device_id": DEVICE_ID,
        "location": "Food-Beverage-Production-Line-A",
        "preprocessed_at": "edge-device",
        "processing_delay_ms": round(random.uniform(56.4, 70.2), 2),  # From iFogSim TUPLE CPU EXECUTION DELAY
        **raw_data
    }
    
    # Add normalization flags based on Food & Beverage standards
    processed["temp_normalized"] = (raw_data["AMBIENT_TEMPERATURE"] - 20) / 15
    processed["humidity_normalized"] = raw_data["HUMIDITY"] / 100
    processed["vibration_normalized"] = raw_data["VIBRATION"] / 8
    processed["motor_load_normalized"] = raw_data["MOTOR_CURRENT"] / 25
    processed["conveyor_efficiency"] = min(raw_data["CONVEYOR_LOAD"] / 400, 1.0)
    processed["flow_efficiency"] = min(raw_data["FLOW_RATE"] / 80, 1.0)
    
    return processed

# Simulate fog-level predictive maintenance analysis (healthAnalysisModule in Java)
def detect_food_beverage_anomalies(preprocessed_data):
    """Simulate predictive maintenance analysis at fog node level for Food & Beverage Manufacturing"""
    anomalies = []
    severity = "normal"
    maintenance_alerts = []
    
    # Temperature anomaly detection for food safety
    if preprocessed_data["AMBIENT_TEMPERATURE"] > 30 or preprocessed_data["AMBIENT_TEMPERATURE"] < 18:
        anomalies.append("TEMPERATURE_SAFETY_ANOMALY")
        maintenance_alerts.append("Temperature outside food safety range")
        severity = "high" if preprocessed_data["AMBIENT_TEMPERATURE"] > 32 else "medium"
    
    # Vibration anomaly detection for equipment health
    if preprocessed_data["VIBRATION"] > 6.0:
        anomalies.append("EQUIPMENT_VIBRATION_ANOMALY")
        maintenance_alerts.append("Excessive equipment vibration detected")
        severity = "critical"
    
    # Motor current anomaly for predictive maintenance
    if preprocessed_data["MOTOR_CURRENT"] > 20.0:
        anomalies.append("MOTOR_OVERLOAD_ANOMALY")
        maintenance_alerts.append("Motor operating above normal current")
        severity = "medium"
    
    # Conveyor load anomaly
    if preprocessed_data["CONVEYOR_LOAD"] > 450:
        anomalies.append("CONVEYOR_OVERLOAD_ANOMALY")
        maintenance_alerts.append("Conveyor belt overloaded")
        severity = "high"
    
    # Flow rate anomaly for production efficiency
    if preprocessed_data["FLOW_RATE"] < 20 or preprocessed_data["FLOW_RATE"] > 90:
        anomalies.append("FLOW_RATE_ANOMALY")
        maintenance_alerts.append("Flow rate outside optimal range")
        severity = "medium" if severity == "normal" else severity
    
    # Humidity anomaly for food safety
    if preprocessed_data["HUMIDITY"] > 75 or preprocessed_data["HUMIDITY"] < 45:
        anomalies.append("HUMIDITY_SAFETY_ANOMALY")
        maintenance_alerts.append("Humidity outside food safety range")
        severity = "medium" if severity == "normal" else severity
    
    analysis_result = {
        **preprocessed_data,
        "anomalies_detected": anomalies,
        "anomaly_count": len(anomalies),
        "severity": severity,
        "maintenance_alerts": maintenance_alerts,
        "fog_analysis_delay_ms": round(random.uniform(266.96, 313.97), 2),  # From iFogSim APPLICATION LOOP DELAYS
        "analyzed_at": "fog-node",
        "predictive_maintenance": True
    }
    
    return analysis_result

# Simulate cloud ML analysis (cloudModule in Java)
def perform_food_beverage_ml_analysis(anomaly_data):
    """Simulate advanced ML analysis in the cloud for Food & Beverage Manufacturing"""
    ml_confidence = random.uniform(0.75, 0.98)
    
    # Advanced pattern analysis based on iFogSim results and Food & Beverage manufacturing
    patterns = []
    if anomaly_data["anomaly_count"] > 2:
        patterns.append("MULTI_SENSOR_CORRELATION")
    
    if "EQUIPMENT_VIBRATION_ANOMALY" in anomaly_data["anomalies_detected"]:
        patterns.append("MECHANICAL_FAILURE_PATTERN")
    
    if "MOTOR_OVERLOAD_ANOMALY" in anomaly_data["anomalies_detected"] and "TEMPERATURE_SAFETY_ANOMALY" in anomaly_data["anomalies_detected"]:
        patterns.append("THERMAL_OVERLOAD_PATTERN")
    
    if "CONVEYOR_OVERLOAD_ANOMALY" in anomaly_data["anomalies_detected"]:
        patterns.append("PRODUCTION_BOTTLENECK_PATTERN")
    
    if "HUMIDITY_SAFETY_ANOMALY" in anomaly_data["anomalies_detected"] or "TEMPERATURE_SAFETY_ANOMALY" in anomaly_data["anomalies_detected"]:
        patterns.append("FOOD_SAFETY_RISK_PATTERN")
    
    # Actions based on severity and patterns (matching Java actuators)
    recommended_actions = []
    if anomaly_data["severity"] == "critical":
        recommended_actions.append("EMERGENCY_ALERT")
    elif anomaly_data["severity"] == "high":
        recommended_actions.append("HEALTH_NOTIFICATION")
        recommended_actions.append("IMMEDIATE_INSPECTION")
    elif anomaly_data["severity"] == "medium":
        recommended_actions.append("HEALTH_NOTIFICATION")
        recommended_actions.append("PREDICTIVE_MAINTENANCE_SCHEDULE")
    else:
        recommended_actions.append("ROUTINE_MONITORING")
    
    ml_result = {
        **anomaly_data,
        "ml_patterns": patterns,
        "ml_confidence": ml_confidence,
        "recommended_actions": recommended_actions,
        "ml_analysis_delay_ms": round(random.uniform(0.20, 0.22), 2),  # From iFogSim _ANALYSIS_TO_CLOUD_
        "cloud_analysis_at": "cloud",
        "food_beverage_safety_check": True
    }
    
    return ml_result

# ========= AWS IoT Integration Functions =========

def publish_to_aws_iot(topic, payload):
    """Publish data to AWS IoT Core"""
    if not iot_client:
        print(f"⚠️  IoT client not initialized. Would publish to {topic}")
        return False
    
    try:
        response = iot_client.publish(
            topic=topic,
            qos=1,
            payload=json.dumps(payload, indent=2)
        )
        return True
    except Exception as e:
        print(f"❌ Error publishing to AWS IoT: {e}")
        return False

def send_device_shadow_update(state):
    """Update AWS IoT Device Shadow"""
    if not iot_client:
        print(f"⚠️  IoT client not initialized. Would update shadow with: {state}")
        return False
        
    try:
        shadow_payload = {
            "state": {
                "reported": state
            }
        }
        
        response = iot_client.update_thing_shadow(
            thingName=THING_NAME,
            payload=json.dumps(shadow_payload)
        )
        print(f"🔄 Device shadow updated successfully")
        return True
    except Exception as e:
        print(f"❌ Error updating device shadow: {e}")
        return False

def simulate_food_beverage_actuator_responses(ml_result):
    """Simulate actuator responses based on ML analysis for Food & Beverage Manufacturing"""
    responses = []
    
    for action in ml_result["recommended_actions"]:
        if action == "EMERGENCY_ALERT":
            responses.append({
                "actuator": "a-emergency-alert",
                "action": "EMERGENCY_ALERT",
                "status": "executed",
                "latency_ms": 0.5,  # From Java actuator latency
                "message": "Critical food safety or equipment issue detected",
                "timestamp": datetime.utcnow().isoformat()
            })
        elif action == "HEALTH_NOTIFICATION":
            responses.append({
                "actuator": "a-health-notification",
                "action": "HEALTH_NOTIFICATION",
                "status": "executed",
                "latency_ms": 0.8,  # From Java actuator latency
                "message": "Predictive maintenance notification sent",
                "timestamp": datetime.utcnow().isoformat()
            })
        elif action == "PREDICTIVE_MAINTENANCE_SCHEDULE":
            responses.append({
                "actuator": "a-maintenance-scheduler",
                "action": "SCHEDULE_MAINTENANCE",
                "status": "executed",
                "latency_ms": 1.0,
                "message": "Predictive maintenance scheduled based on sensor patterns",
                "timestamp": datetime.utcnow().isoformat()
            })
        elif action == "ROUTINE_MONITORING":
            responses.append({
                "actuator": "a-monitoring-system",
                "action": "CONTINUE_MONITORING",
                "status": "executed",
                "latency_ms": 0.3,
                "message": "System operating within normal parameters",
                "timestamp": datetime.utcnow().isoformat()
            })
    
    return responses

# ========= Main Simulation Loop =========

def run_food_beverage_predictive_maintenance_simulation():
    """Main simulation loop matching iFogSim Food & Beverage Manufacturing architecture"""
    print("🚀 Starting AWS IoT Food & Beverage Predictive Maintenance Simulation...")
    print(f"📡 Connected to AWS IoT Endpoint: {AWS_IOT_ENDPOINT}")
    print(f"🔧 Device: {DEVICE_ID} | Thing: {THING_NAME}")
    print("🍽️  Topic: Fog-Enabled IoT Monitoring and Predictive Maintenance for Food and Beverage Manufacturing")
    print("=" * 80)
    
    simulation_count = 0
    
    try:
        while True:
            simulation_count += 1
            print(f"\n🔄 Simulation Cycle #{simulation_count}")
            print("-" * 50)
            
            # Step 1: Generate raw sensor data from Food & Beverage sensors
            raw_sensor_data = generate_food_beverage_sensor_data()
            print(f"📊 Food & Beverage Sensor Data: {json.dumps(raw_sensor_data, indent=2)}")
            
            # Step 2: Edge preprocessing (biometricModule in Java)
            preprocessed_data = preprocess_food_beverage_data(raw_sensor_data)
            print(f"🔧 Edge Preprocessing Complete (Delay: {preprocessed_data['processing_delay_ms']}ms)")
            
            # Publish preprocessed data
            publish_to_aws_iot(TOPICS["edge_preprocessed"], preprocessed_data)
            
            # Step 3: Fog predictive maintenance analysis (healthAnalysisModule in Java)
            anomaly_analysis = detect_food_beverage_anomalies(preprocessed_data)
            print(f"🚨 Predictive Maintenance Analysis: {anomaly_analysis['anomaly_count']} anomalies, Severity: {anomaly_analysis['severity']}")
            if anomaly_analysis['maintenance_alerts']:
                print(f"⚠️  Maintenance Alerts: {', '.join(anomaly_analysis['maintenance_alerts'])}")
            
            # Publish anomaly data
            publish_to_aws_iot(TOPICS["fog_anomalies"], anomaly_analysis)
            
            # Step 4: Cloud ML analysis (cloudModule in Java)
            ml_result = perform_food_beverage_ml_analysis(anomaly_analysis)
            print(f"🧠 ML Analysis: Confidence {ml_result['ml_confidence']:.2f}, Actions: {ml_result['recommended_actions']}")
            
            # Publish ML results
            publish_to_aws_iot(TOPICS["cloud_ml"], ml_result)
            
            # Step 5: Actuator responses (EMERGENCY_ALERT and HEALTH_NOTIFICATION from Java)
            actuator_responses = simulate_food_beverage_actuator_responses(ml_result)
            for response in actuator_responses:
                print(f"⚡ Actuator Response: {response['actuator']} -> {response['action']}")
                publish_to_aws_iot(TOPICS["actuator_responses"], response)
            
            # Step 6: Update device shadow with current state
            device_state = {
                "ambient_temperature": raw_sensor_data["AMBIENT_TEMPERATURE"],
                "humidity": raw_sensor_data["HUMIDITY"],
                "vibration": raw_sensor_data["VIBRATION"],
                "motor_current": raw_sensor_data["MOTOR_CURRENT"],
                "conveyor_load": raw_sensor_data["CONVEYOR_LOAD"],
                "flow_rate": raw_sensor_data["FLOW_RATE"],
                "anomalies": anomaly_analysis["anomaly_count"],
                "severity": anomaly_analysis["severity"],
                "food_safety_status": "OK" if anomaly_analysis["severity"] in ["normal", "low"] else "ALERT",
                "last_update": datetime.utcnow().isoformat(),
                "simulation_cycle": simulation_count
            }
            send_device_shadow_update(device_state)
            
            # Simulate the actual execution delay from iFogSim results
            edge_delay = preprocessed_data.get("processing_delay_ms", 61.87)  # Average from iFogSim TUPLE CPU EXECUTION DELAY
            fog_delay = anomaly_analysis.get("fog_analysis_delay_ms", 290.46)  # Average from APPLICATION LOOP DELAYS
            cloud_delay = ml_result.get("ml_analysis_delay_ms", 0.21)
            
            # Ensure all values are numeric
            if isinstance(edge_delay, (int, float)):
                edge_ms = float(edge_delay)
            else:
                edge_ms = 61.87
                
            if isinstance(fog_delay, (int, float)):
                fog_ms = float(fog_delay)
            else:
                fog_ms = 290.46
                
            if isinstance(cloud_delay, (int, float)):
                cloud_ms = float(cloud_delay)
            else:
                cloud_ms = 0.21
            
            total_delay = (edge_ms + fog_ms + cloud_ms) / 1000.0
            
            print(f"⏱️  Total Processing Delay: {total_delay:.3f}s")
            print("✅ Food & Beverage simulation cycle completed")
            
            # Wait before next cycle (matching SENSOR_TRANSMISSION_TIME from Java)
            time.sleep(3.0)  # From Java SENSOR_TRANSMISSION_TIME = 3.0
            
    except KeyboardInterrupt:
        print("\n🛑 Food & Beverage simulation interrupted by user")
    except Exception as e:
        print(f"\n❌ Food & Beverage simulation error: {e}")
    finally:
        print("🔌 Food & Beverage simulation terminated")

# ========= AWS Setup Functions =========

def setup_aws_iot_resources():
    """Set up AWS IoT resources if they don't exist"""
    try:
        # Check if thing exists
        boto3.client('iot').describe_thing(thingName=THING_NAME)
        print(f"✅ Thing '{THING_NAME}' already exists")
    except:
        try:
            # Create thing
            boto3.client('iot').create_thing(thingName=THING_NAME)
            print(f"✅ Created thing '{THING_NAME}'")
        except Exception as e:
            print(f"⚠️  Could not create thing: {e}")

def test_aws_iot_connection():
    """Test AWS IoT connection and publish a test message"""
    if not iot_client:
        print("❌ Cannot test connection - IoT client not initialized")
        return False
    
    try:
        test_payload = {
            "message": "Test connection from Thanay's Food & Beverage IoT simulation",
            "timestamp": datetime.utcnow().isoformat(),
            "device": DEVICE_ID,
            "thing": THING_NAME,
            "project": "Fog-Enabled IoT Monitoring and Predictive Maintenance for Food and Beverage Manufacturing"
        }
        
        # Test publishing to each configured topic
        for topic_name, topic_path in TOPICS.items():
            response = iot_client.publish(
                topic=f"{topic_path}/test",
                qos=1,
                payload=json.dumps(test_payload)
            )
            print(f"✅ Test message sent to {topic_name}: {topic_path}/test")
        
        return True
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def print_food_beverage_simulation_info():
    """Print Food & Beverage simulation information"""
    print("""
🎯 Fog-Enabled IoT Monitoring and Predictive Maintenance for Food and Beverage Manufacturing
REDACTED_40CH_SECRETREDACTED_40CH_SECRET==========
Based on iFogSim Java implementation with AWS IoT integration - By Thanay

📊 Sensors: AMBIENT_TEMPERATURE, HUMIDITY, VIBRATION, MOTOR_CURRENT, CONVEYOR_LOAD, FLOW_RATE
🔧 Edge Processing: biometricModule (Data preprocessing for Food & Beverage sensors)
🚨 Fog Analysis: healthAnalysisModule (Predictive maintenance analysis)
🧠 Cloud ML: cloudModule (Advanced pattern recognition and safety analysis)
⚡ Actuators: EMERGENCY_ALERT, HEALTH_NOTIFICATION (From Java simulation)

📈 Expected delays (from iFogSim results):
- Critical maintenance loop (VIBRATION): ~266.96ms
- Routine process loop (HUMIDITY): ~313.97ms  
- Average sensor processing: 56.4-70.2ms

🍽️ AWS IoT Topics:
- thanay/food-beverage/edge/{device}/sensor-data
- thanay/food-beverage/fog/{device}/predictive-maintenance
- thanay/food-beverage/cloud/{device}/ml-analysis
- thanay/food-beverage/actuators/{device}/responses
- Individual sensor topics for each Food & Beverage sensor
""")

# ========= Main Execution =========

if __name__ == "__main__":
    print("🚀 Starting Thanay's AWS IoT Food & Beverage Predictive Maintenance Simulation...")
    
    if AWS_IOT_ENDPOINT:
        print_food_beverage_simulation_info()
        setup_aws_iot_resources()
        
        # Test connection before starting simulation
        print("\n🔍 Testing AWS IoT connection...")
        if test_aws_iot_connection():
            print("✅ Connection test successful!")
            print("\n🎬 Starting Food & Beverage simulation in 3 seconds...")
            time.sleep(3)
            run_food_beverage_predictive_maintenance_simulation()
        else:
            print("❌ Connection test failed. Please check your AWS IoT setup.")
    else:
        print(f"""
❌ Could not get AWS IoT endpoint. 

📋 Current configuration status:
- Config file loaded: {'Yes' if AWS_CONFIG else 'No'}
- Endpoint available: {'No' if not AWS_IOT_ENDPOINT else 'Yes'}

Please ensure:
1. aws-iot-config.json exists with proper configuration
2. AWS CLI is installed and configured: aws configure
3. You have proper AWS IoT permissions

💡 Quick setup commands:
aws iot create-thing --thing-name EdgeDevice001
aws iot create-policy --policy-name ThanayIoTPolicy --policy-document '{
  "Version": "2012-10-17",
  "Statement": [{{"Effect": "Allow", "Action": "iot:*", "Resource": "*"}}]
}'
""")
