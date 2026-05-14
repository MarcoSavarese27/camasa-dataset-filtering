import os
import json
import folium
from pyproj import Proj, Transformer
import numpy as np
import pandas as pd
import random

JSON_PATH = "dataset_stage6/cam"
END_PATH = "dataset_stage_end/cam"
def list_to_dict(data: list[dict]) -> dict:
    return {i : data[i] for i in range(len(data))}

def interpolate_data(data, transformer):
    # data.to_csv("data.csv", index=False)

    data = data.sort_values(by=['stationID', 'timestamp']).reset_index(drop=True)
    data['interpolated'] = False

    interpolated = []

    for i in range(len(data) - 1):
        current_row = data.iloc[i]
        next_row = data.iloc[i + 1]

        # I check if they belong to the the same StationId
        if current_row['stationID'] == next_row['stationID']:
            # Since i know that the message comes from the same stationId i want to interpolate
            # the data. However, using only the generationDeltaTime is incorrect because it "resets" itself
            # every 65536ms, so, i also exploit the time when the CAM message has been received to the RSU
            # in order to obtain a sort of absolute timing (it's not perfect, but it is useful to establish
            # a correct timing order).
            delta_receive = (next_row['timestamp'] - current_row['timestamp']).total_seconds() * 1000

            delta_generationDelta = abs(next_row['generationDeltaTime'] - current_row['generationDeltaTime'])
            delta_generationDelta = min(delta_generationDelta, 65536 - delta_generationDelta)

            # I set the delta to 1050 to occount possible slowness in the creation of the CAM message
            if delta_generationDelta <= 1050 and delta_receive <= 65536 and delta_receive >= 0:
                # I want to analyse if i need to interpolate the data

                steps = round(delta_generationDelta / 100)
                x = np.linspace(current_row['x'], next_row['x'], steps + 1)
                y = np.linspace(current_row['y'], next_row['y'], steps + 1)
                speed = np.linspace(current_row['Speed'], next_row['Speed'], steps + 1)
                timestamp = np.linspace(current_row['timestamp'].value, next_row['timestamp'].value, steps + 1)

                if next_row['generationDeltaTime'] >= current_row['generationDeltaTime']:
                    generationDeltaTime = next_row['generationDeltaTime'] - current_row['generationDeltaTime']
                else:
                    generationDeltaTime = (65536 - current_row['generationDeltaTime']) + next_row['generationDeltaTime']

                assert generationDeltaTime <= 65536, f"Error, value of generationDeltaTime: {generationDeltaTime}"

                generationDeltaTime = (current_row['generationDeltaTime'] + np.linspace(0, generationDeltaTime,
                                                                                        steps + 1)) % 65536

                deltaHeading = (next_row['Heading'] - current_row['Heading'] + 180) % 360 - 180
                deltaHeading = (current_row['Heading'] + np.linspace(0, deltaHeading, steps + 2)) % 360
                # print(f"Number of values in interpolated data: {len(interpolated)}")
                for step in range(1, steps):
                    lon, lat = transformer.transform(x[step], y[step])
                    interpolated.append({
                        'stationID': current_row['stationID'],
                        'generationDeltaTime': generationDeltaTime[step],
                        'Heading': deltaHeading[step],
                        'Speed': speed[step],
                        'x': x[step],
                        'y': y[step],
                        'interpolated': True,
                        'Latitude': lat,
                        'Longitude': lon,
                        'timestamp': pd.to_datetime(timestamp[step])
                    })

    data = pd.concat([data, pd.DataFrame(interpolated)], ignore_index=True)
    data = data.sort_values(by=['stationID', 'generationDeltaTime']).reset_index(drop=True)
    return data

def marco_interpolo(last_processing_date: str) -> None:
    os.makedirs(END_PATH, exist_ok=True)

    latlon2utm = Proj(
        proj="utm",
        zone=32,
        ellps="WGS84",
        datum="WGS84",
        units="m",
    )
    utm2latlon = Proj(proj="latlon", datum="WGS84")
    transformer = Transformer.from_proj(latlon2utm, utm2latlon)

    folders = os.listdir(JSON_PATH)

    for ip in folders:
        ip_input_dir = os.path.join(JSON_PATH, ip)
        ip_output_dir = os.path.join(END_PATH, ip)
        os.makedirs(ip_output_dir, exist_ok=True)

        for _, json_file in enumerate(os.listdir(ip_input_dir)):
            file_date = json_file.split('gn_')[1].split('_attached_parsed.json')[0]
            if file_date < last_processing_date:
                continue
            json_name = json_file.split(".json")[0]
            json_path = os.path.join(ip_input_dir, json_name)
            output_dir = os.path.join(ip_output_dir, json_name)
            os.makedirs(output_dir, exist_ok=True)

            data = pd.read_json(json_path + ".json")

            if data.empty:
                continue
            
            data['Speed']/=100
            data['Heading']/=10
            data['Latitude']/=10000000
            data['Longitude']/=10000000
            data[['x','y']]=np.column_stack(latlon2utm(data['Longitude'],data['Latitude']))

            default_map = folium.Map(
            location=[data['Latitude'].mean(), data['Longitude'].mean()],
            zoom_start=14,
            tiles='cartodbpositron'
            )

        # Genera un colore diverso per ogni stationID
            unique_ids = data['stationID'].unique()

            def random_color():
                return "#{:06x}".format(random.randint(0, 0xFFFFFF))

            color_map = {station_id: random_color() for station_id in unique_ids}

            # Aggiunta puntini colorati
            for _, row in data.iterrows():
                folium.CircleMarker(
                    location=[row['Latitude'], row['Longitude']],
                    radius=4,  # dimensione puntino
                    color=color_map[row['stationID']],
                    fill=True,
                    fill_color=color_map[row['stationID']],
                    fill_opacity=0.8,
                    popup=f"StationID: {row['stationID']}"
                ).add_to(default_map)

            # Salvataggio
            default_map.save(os.path.join(output_dir, "map_default.html"))

            data = interpolate_data(data, transformer)
            #json.dump(data, os.path.join(output_dir, json_name + "_interpolated.json"))
            data.to_csv(os.path.join(output_dir, "interpolatedCAM.csv"), index=False, sep=";")
            data.to_json(os.path.join(output_dir, json_name + "_interpolated.json"))

            interpolated_map = folium.Map(
            location=[data['Latitude'].mean(), data['Longitude'].mean()],
            zoom_start=14,
            tiles='cartodbpositron'
            )

            # Aggiunta puntini colorati
            for _, row in data.iterrows():
                print("RoW: ", row['interpolated'])
                color = 'red' if row['interpolated'] == True else 'blue'

                folium.CircleMarker(
                    location=[row['Latitude'], row['Longitude']],
                    radius=4,
                    color=color,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.8,
                    popup=(
                        f"StationID: {row['stationID']}<br>"
                        f"Interpolated: {row['interpolated']}"
                    )
                ).add_to(interpolated_map)

            # Salvataggio
            interpolated_map.save(os.path.join(output_dir, "map_interpolated.html"))
    
def interpolate(last_processing_date: str) -> None:
    marco_interpolo(last_processing_date)