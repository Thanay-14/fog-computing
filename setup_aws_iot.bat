@echo off
echo 🚀 Setting up AWS IoT for Real-Time Anomaly Detection Simulation...

REM Variables
set THING_NAME=EdgeDevice001
set POLICY_NAME=ThanayIoTPolicy
set CERT_DIR=aws-iot-certs

REM Create certificates directory
if not exist %CERT_DIR% mkdir %CERT_DIR%

REM Step 1: Get AWS IoT Endpoint
echo 📡 Getting AWS IoT Endpoint...
for /f "tokens=*" %%i in ('aws iot describe-endpoint --endpoint-type iot:Data-ATS --query endpointAddress --output text') do set ENDPOINT=%%i
echo ✅ Your AWS IoT Endpoint: %ENDPOINT%

REM Step 2: Create IoT Thing
echo 🔧 Creating IoT Thing: %THING_NAME%...
aws iot create-thing --thing-name %THING_NAME%
echo ✅ Thing created successfully

REM Step 3: Create certificates
echo 🔐 Creating device certificates...
for /f "tokens=*" %%i in ('aws iot create-keys-and-certificate --set-as-active --certificate-pem-outfile "%CERT_DIR%/device-certificate.pem.crt" --public-key-outfile "%CERT_DIR%/public-key.pem.key" --private-key-outfile "%CERT_DIR%/private-key.pem.key" --query certificateArn --output text') do set CERT_ARN=%%i
echo ✅ Certificates created with ARN: %CERT_ARN%

REM Step 4: Create IoT Policy
echo 📜 Creating IoT Policy: %POLICY_NAME%...
(
echo {
echo   "Version": "2012-10-17",
echo   "Statement": [
echo     {
echo       "Effect": "Allow",
echo       "Action": [
echo         "iot:Connect",
echo         "iot:Publish",
echo         "iot:Subscribe",
echo         "iot:Receive",
echo         "iot:GetThingShadow",
echo         "iot:UpdateThingShadow",
echo         "iot:DeleteThingShadow"
echo       ],
echo       "Resource": "*"
echo     }
echo   ]
echo }
) > iot-policy.json

aws iot create-policy --policy-name %POLICY_NAME% --policy-document file://iot-policy.json
echo ✅ Policy created successfully

REM Step 5: Attach policy to certificate
echo 🔗 Attaching policy to certificate...
aws iot attach-policy --policy-name %POLICY_NAME% --target %CERT_ARN%
echo ✅ Policy attached to certificate

REM Step 6: Attach certificate to thing
echo 🔗 Attaching certificate to thing...
aws iot attach-thing-principal --thing-name %THING_NAME% --principal %CERT_ARN%
echo ✅ Certificate attached to thing

REM Step 7: Download Amazon Root CA
echo 📥 Downloading Amazon Root CA...
powershell -Command "Invoke-WebRequest -Uri 'https://www.amazontrust.com/repository/AmazonRootCA1.pem' -OutFile '%CERT_DIR%/AmazonRootCA1.pem'"
echo ✅ Root CA downloaded

REM Step 8: Create configuration file
echo 📝 Creating configuration file...
(
echo {
echo   "endpoint": "%ENDPOINT%",
echo   "thing_name": "%THING_NAME%",
echo   "certificate_path": "%CERT_DIR%/device-certificate.pem.crt",
echo   "private_key_path": "%CERT_DIR%/private-key.pem.key",
echo   "root_ca_path": "%CERT_DIR%/AmazonRootCA1.pem",
echo   "client_id": "thanay-fog-iot-food-beverage-device",
echo   "project_topic": "Fog-Enabled IoT Monitoring and Predictive Maintenance for Food and Beverage Manufacturing using Industry and Factory Sensors",
echo   "topics": {
echo     "edge_preprocessed": "thanay/food-beverage/edge/EdgeDevice001/sensor-data",
echo     "fog_anomalies": "thanay/food-beverage/fog/EdgeDevice001/predictive-maintenance",
echo     "cloud_ml": "thanay/food-beverage/cloud/EdgeDevice001/ml-analysis",
echo     "actuator_responses": "thanay/food-REDACTED_40CH_SECRETes",
echo     "ambient_temperature": "thanay/food-beverage/sensors/EdgeDevice001/ambient-temperature",
echo     "humidity": "thanay/food-beverage/sensors/EdgeDevice001/humidity",
echo     "vibration": "thanay/food-REDACTED_40CH_SECRET",
echo     "motor_current": "thanay/food-beverage/sensors/EdgeDevice001/motor-current",
echo     "conveyor_load": "thanay/food-beverage/sensors/EdgeDevice001/conveyor-load",
echo     "flow_rate": "thanay/food-beverage/sensors/EdgeDevice001/flow-rate",
echo     "emergency_alert": "thanay/food-REDACTED_40CH_SECRETcy-alert",
echo     "health_notification": "thanay/food-beverage/actuators/EdgeDevice001/health-notification"
echo   }
echo }
) > aws-iot-config.json

echo ✅ Configuration file created: aws-iot-config.json

REM Clean up
del iot-policy.json

echo.
echo 🎉 AWS IoT Setup Complete!
echo REDACTED_40CH_SECRET========
echo 📁 Certificates saved in: %CERT_DIR%
echo 📡 IoT Endpoint: %ENDPOINT%
echo 🔧 Thing Name: %THING_NAME%
echo 📜 Policy Name: %POLICY_NAME%
echo.
echo 📝 Next steps:
echo 1. Update your Python script with the endpoint: %ENDPOINT%
echo 2. Use the certificates for secure connection
echo 3. Run the simulation script
echo.
echo 🔍 To test the connection:
echo aws iot-data publish --topic "thanay/food-beverage/test" --payload "{\"message\":\"Hello from Thanay - Food & Beverage IoT System\"}"

pause
