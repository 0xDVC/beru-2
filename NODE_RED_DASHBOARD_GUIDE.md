# Node-RED Dashboard Setup Guide for Digital Twin

## Overview
This guide will help you set up interactive dashboard controls in Node-RED for your Digital Twin system. The dashboard will allow you to:
- Monitor real-time telemetry data
- View AI model predictions
- Inject faults interactively using sliders
- Control the simulation

## Prerequisites
1. Node-RED is running and accessible at `http://localhost:1880`
2. The basic flow is already set up with MQTT broker connection
3. Dashboard nodes are installed (they come with Node-RED by default)

## Step 1: Install Dashboard Nodes (if not already installed)

1. Open Node-RED at `http://localhost:1880`
2. Go to **Menu** → **Manage palette**
3. Click on **Install** tab
4. Search for `node-red-dashboard`
5. Click **Install** if not already installed

## Step 2: Create Dashboard Layout

### 2.1 Add Dashboard Tab
1. Drag a **dashboard tab** node from the dashboard section
2. Configure it:
   - **Name**: "Digital Twin Control"
   - **Title**: "Mining Motor Digital Twin"
   - **Icon**: Choose an appropriate icon (e.g., settings)

### 2.2 Add Dashboard Group
1. Drag a **dashboard group** node
2. Configure it:
   - **Name**: "Motor Controls"
   - **Title**: "Motor Control Panel"
   - **Width**: "12" (full width)

## Step 3: Add Interactive Controls

### 3.1 Condition Selection Buttons
Add buttons to select different motor conditions:

1. **Drag 4 dashboard button nodes**
2. Configure each button:

**Button 1 - Healthy Motor (HM):**
- **Name**: "btn_healthy"
- **Label**: "Healthy Motor (HM)"
- **Payload**: `{"condition_override": "HM"}`
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

**Button 2 - Rotor Fault (RF):**
- **Name**: "btn_rotor_fault"
- **Label**: "Rotor Fault (RF)"
- **Payload**: `{"condition_override": "RF"}`
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

**Button 3 - Brake Failure (BF):**
- **Name**: "btn_brake_failure"
- **Label**: "Brake Failure (BF)"
- **Payload**: `{"condition_override": "BF"}`
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

**Button 4 - Service Factor (SF):**
- **Name**: "btn_service_factor"
- **Label**: "Service Factor (SF)"
- **Payload**: `{"condition_override": "SF"}`
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

### 3.2 Sensor Value Sliders
Add sliders for interactive fault injection:

1. **Drag 5 dashboard slider nodes**
2. Configure each slider:

**Accelerometer 1 Slider:**
- **Name**: "slider_accel1"
- **Label**: "Accelerometer 1 (m/s²)"
- **Min**: -200
- **Max**: 200
- **Step**: 1
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

**Accelerometer 2 Slider:**
- **Name**: "slider_accel2"
- **Label**: "Accelerometer 2 (m/s²)"
- **Min**: -200
- **Max**: 200
- **Step**: 1
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

**Accelerometer 3 Slider:**
- **Name**: "slider_accel3"
- **Label**: "Accelerometer 3 (m/s²)"
- **Min**: -200
- **Max**: 200
- **Step**: 1
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

**Microphone Slider:**
- **Name**: "slider_mic"
- **Label**: "Microphone (V)"
- **Min**: -2
- **Max**: 2
- **Step**: 0.01
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

**Temperature Slider:**
- **Name**: "slider_temp"
- **Label**: "Temperature (°C)"
- **Min**: 20
- **Max**: 50
- **Step**: 0.1
- **Topic**: "motor/control"
- **Group**: "Motor Controls"

## Step 4: Add Monitoring Displays

### 4.1 Telemetry Display
1. **Drag a dashboard text node**
2. Configure it:
   - **Name**: "telemetry_display"
   - **Label**: "Current Telemetry"
   - **Format**: `{{msg.payload}}`
   - **Group**: "Motor Controls"

### 4.2 Predictions Display
1. **Drag another dashboard text node**
2. Configure it:
   - **Name**: "predictions_display"
   - **Label**: "AI Predictions"
   - **Format**: `{{msg.payload}}`
   - **Group**: "Motor Controls"

## Step 5: Connect Dashboard Controls

### 5.1 Connect Control Buttons
1. Connect each button to the **generate synthetic data** function node
2. The function node will receive the `condition_override` message

### 5.2 Connect Sliders
1. Connect each slider to the **generate synthetic data** function node
2. The function node will receive the sensor values for override

### 5.3 Connect Displays
1. Connect the **Subscribe to Telemetry** node to the **telemetry_display**
2. Connect the **Subscribe to Predictions** node to the **predictions_display**

## Step 6: Update Function Node

The function node already supports dashboard controls. Make sure it includes this logic:

```javascript
// Allow override from dashboard or external input
if (msg.condition_override) {
    condition = msg.condition_override;
} else if (msg.payload && msg.payload.condition) {
    condition = msg.payload.condition;
}

// Override with slider values if present (for interactive fault injection)
if (msg.accel1 !== undefined) accel1 = msg.accel1;
if (msg.accel2 !== undefined) accel2 = msg.accel2;
if (msg.accel3 !== undefined) accel3 = msg.accel3;
if (msg.mic    !== undefined) mic    = msg.mic;
if (msg.temp   !== undefined) temp   = msg.temp;
```

## Step 7: Access the Dashboard

1. Deploy your flow
2. Access the dashboard at: `http://localhost:1880/ui`
3. You should see the "Digital Twin Control" tab

## Usage Instructions

### Basic Operation
1. **Start with Healthy Motor**: Click the "Healthy Motor (HM)" button
2. **Monitor Telemetry**: Watch the real-time sensor values
3. **View Predictions**: See the AI model's fault predictions
4. **Inject Faults**: Use sliders to introduce anomalies

### Interactive Fault Injection
1. **Rotor Fault Simulation**:
   - Click "Rotor Fault (RF)" button, or
   - Increase Accelerometer values using sliders

2. **Brake Failure Simulation**:
   - Click "Brake Failure (BF)" button, or
   - Increase vibration levels significantly

3. **Service Factor Simulation**:
   - Click "Service Factor (SF)" button, or
   - Increase temperature and vibration

4. **Custom Fault Injection**:
   - Use individual sliders to create custom fault conditions
   - Observe how the AI model responds to different sensor combinations

## Troubleshooting

### Dashboard Not Loading
- Check if dashboard nodes are installed
- Verify the dashboard URL: `http://localhost:1880/ui`
- Check browser console for errors

### Controls Not Working
- Ensure all nodes are properly connected
- Check that the function node supports the control messages
- Verify MQTT broker connection

### Data Not Updating
- Check MQTT topics are correct
- Verify the inject node is running
- Check debug nodes for data flow

## Advanced Features

### Custom Dashboard Layout
You can customize the dashboard by:
- Adding more groups for different sections
- Using different widget types (gauges, charts, etc.)
- Customizing colors and themes

### Data Logging
Add a **dashboard chart** node to visualize historical data:
1. Drag a **dashboard chart** node
2. Configure it to display sensor values over time
3. Connect it to the telemetry data

### Alerts and Notifications
Add **dashboard notification** nodes for:
- High fault probabilities
- Critical sensor values
- System status changes

## Next Steps

1. **Test the System**: Try different fault scenarios
2. **Validate Predictions**: Compare AI predictions with injected conditions
3. **Optimize Parameters**: Adjust slider ranges based on real-world data
4. **Add More Features**: Consider adding historical data, alerts, or custom visualizations

This dashboard setup will give you a fully interactive Digital Twin system where you can demonstrate real-time monitoring, fault prediction, and decision-making capabilities! 