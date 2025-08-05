import serial
import csv
import time
import pandas as pd
import matplotlib.pyplot as plt

ARDUINO_PORT = 'COM3' 
BAUD_RATE = 9600
CAPTURE_DURATION_SECONDS = 60
DATA_FILENAME = 'datalog.csv'

def log_data():
    print(f"Connecting to Arduino on port {ARDUINO_PORT}...")
    try:
        ser = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=2)
        print("Connection successful. Waiting for data...")
        time.sleep(2)
    except serial.SerialException as e:
        print(f"Error: Could not open serial port {ARDUINO_PORT}. {e}")
        print("Please ensure you have the correct port name and the Arduino is connected.")
        return

    print(f"Starting data capture for {CAPTURE_DURATION_SECONDS} seconds...")
    start_time = time.time()
    
    with open(DATA_FILENAME, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp_ms', 'temperature_celsius', 'servo_position_degrees'])

        while time.time() - start_time < CAPTURE_DURATION_SECONDS:
            try:
                line = ser.readline().decode('utf-8').strip()
                if line:
                    print(f"Received: {line}")
                    data = line.split(',')
                    if len(data) == 3:
                        writer.writerow(data)
            except KeyboardInterrupt:
                print("Data capture interrupted by user.")
                break
            except Exception as e:
                print(f"An error occurred: {e}")

    ser.close()
    print(f"Data capture complete. Data saved to {DATA_FILENAME}")

def analyze_and_visualize():
    print("Analyzing and visualizing data...")
    try:
        df = pd.read_csv(DATA_FILENAME)
    except FileNotFoundError:
        print(f"Error: {DATA_FILENAME} not found. Please run the data logger first.")
        return

    if df.empty:
        print("Data file is empty. Nothing to analyze.")
        return

    fig, ax1 = plt.subplots(figsize=(12, 7))

    color = 'tab:red'
    ax1.set_xlabel('Time (ms)')
    ax1.set_ylabel('Temperature (°C)', color=color)
    ax1.plot(df['timestamp_ms'], df['temperature_celsius'], color=color, marker='o', label='Sensor Temperature')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.axhline(y=25.0, color='gray', linestyle='--', label='Setpoint (25°C)')

    ax2 = ax1.twinx()
    color = 'tab:blue'
    ax2.set_ylabel('Servo Position (degrees)', color=color)
    ax2.plot(df['timestamp_ms'], df['servo_position_degrees'], color=color, marker='x', linestyle='--', label='Servo Position')
    ax2.tick_params(axis='y', labelcolor=color)

    plt.title('Smart Temperature Controller Performance')
    fig.legend(loc="upper right", bbox_to_anchor=(1,1), bbox_transform=ax1.transAxes)
    plt.grid(True)
    fig.tight_layout()
    plt.show()

if __name__ == '__main__':
    log_data()
    analyze_and_visualize()
