import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Change the folder path with your folder
folder_path = 'C:/Users/orifa/Documents/Ithaca/'
# Change file type in place with .txt (You wont have to if you're using the same website)
txt_files = [f for f in os.listdir(folder_path) if f.endswith('.txt')]
data_frames = []
for txt_file in txt_files:
    file_path = os.path.join(folder_path, txt_file)

    # Information from the header file (Daily)
    data = pd.read_csv(file_path, delim_whitespace=True, header=None, names=[
        'WBANNO', 'LST_DATE', 'CRX_VN', 'LONGITUDE', 'LATITUDE', 'T_DAILY_MAX',
        'T_DAILY_MIN', 'T_DAILY_MEAN', 'T_DAILY_AVG', 'P_DAILY_CALC', 'SOLARAD_DAILY',
        'SUR_TEMP_DAILY_TYPE', 'SUR_TEMP_DAILY_MAX', 'SUR_TEMP_DAILY_MIN',
        'SUR_TEMP_DAILY_AVG', 'RH_DAILY_MAX', 'RH_DAILY_MIN', 'RH_DAILY_AVG',
        'SOIL_MOISTURE_5_DAILY', 'SOIL_MOISTURE_10_DAILY', 'SOIL_MOISTURE_20_DAILY',
        'SOIL_MOISTURE_50_DAILY', 'SOIL_MOISTURE_100_DAILY', 'SOIL_TEMP_5_DAILY',
        'SOIL_TEMP_10_DAILY', 'SOIL_TEMP_20_DAILY', 'SOIL_TEMP_50_DAILY',
        'SOIL_TEMP_100_DAILY'])

    # Converts LST_DATE to datetime
    data['LST_DATE'] = pd.to_datetime(data['LST_DATE'], format='%Y%m%d')

    # Filters columns date, precipitation, and soil moisture
    data = data[['LST_DATE', 'P_DAILY_CALC', 'SOIL_MOISTURE_10_DAILY']]

    # Filters out rows with missing data or invalid values
    data = data[data['P_DAILY_CALC'] != -9999.0]
    data = data[data['P_DAILY_CALC'] != -99.0]
    data = data[data['P_DAILY_CALC'] < 100]
    data = data[data['SOIL_MOISTURE_10_DAILY'] != -99.0]
    data = data[data['SOIL_MOISTURE_10_DAILY'] != -9999.0]
    data_frames.append(data)

# Concatenates all the data frames into a single data frame
combined_data = pd.concat(data_frames)

# Filters out rows with precipitation below 1 mm
combined_data = combined_data[combined_data['P_DAILY_CALC'] >= 1.0]

# Calculates the 95th percentile for precipitation and soil moisture
precipitation_95th_percentile = np.percentile(combined_data['P_DAILY_CALC'], 95)
soil_moisture_95th_percentile = np.percentile(combined_data['SOIL_MOISTURE_10_DAILY'], 5)

# Create a single graph for all the data
plt.figure(figsize=(25, 6))

# Precipitation Subplot
plt.subplot(1, 2, 2)
plt.plot(combined_data['LST_DATE'], combined_data['P_DAILY_CALC'], label='Precipitation')
plt.xlabel('Date')
plt.ylabel('Precipitation')
plt.title(f'Precipitation Over Time\n95th Percentile: {precipitation_95th_percentile:.2f}')
plt.grid(True)

# Soil Moisture Subplot
plt.subplot(1, 2, 1)
plt.plot(combined_data['LST_DATE'], combined_data['SOIL_MOISTURE_10_DAILY'], label='Soil Moisture (10cm)')
plt.xlabel('Date')
plt.ylabel('Soil Moisture (10cm)')
plt.title(f'Soil Moisture Over Time\n5th Percentile: {soil_moisture_95th_percentile:.2f}')
plt.grid(True)

# Checks if soil moisture was below or equal to the 5th percentile
soil_moisture_below_5th = combined_data['SOIL_MOISTURE_10_DAILY'] <= soil_moisture_95th_percentile

# Checks if precipitation was over or equal to the 95th percentile on the next day
precipitation_next_day_over_95th = combined_data['P_DAILY_CALC'].shift(-1) >= precipitation_95th_percentile

# Combines the two conditions to create a binary indicator
indicator = (soil_moisture_below_5th & precipitation_next_day_over_95th).astype(int)

# Finds and print the dates when the condition is met (indicator value is 1)
condition_met_dates = combined_data.loc[indicator == 1, 'LST_DATE']
for date in condition_met_dates:
    date_str = date.strftime('%Y-%m-%d')  # Formats the date to remove the time component

    # Finds the next day's data
    next_day = combined_data[combined_data['LST_DATE'] == date + pd.DateOffset(days=1)]

    # Calculates condition for soil moisture and precipitation
    if not next_day.empty:
        next_day_precipitation = next_day['P_DAILY_CALC'].values[0]
        next_day_date_str = (date + pd.DateOffset(days=1)).strftime('%Y-%m-%d')

        if next_day_precipitation >= precipitation_95th_percentile:
            corresponding_sm = combined_data.loc[combined_data['LST_DATE'] == date, 'SOIL_MOISTURE_10_DAILY'].values[0]
            print(f"Soil moisture was below 5th percentile on: {date_str} (Soil moisture: {corresponding_sm:.2f})")
            print(
                f"Next day, the precipitation was above 95th percentile on: {next_day_date_str} (Precipitation: {next_day_precipitation:.2f} mm)\n")
    else:
        continue

plt.subplots_adjust(wspace=0.3)  # Adjust the horizontal space
plt.show()