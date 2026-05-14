import json, os
from dateutil import parser
import haversine as hs

def attach_eval(mex1: dict, mex2:dict) -> bool:
    # Time
    timestamp_mex1_parsed = parser.parse(mex1['timestamp'])
    timestamp_mex2_parsed = parser.parse(mex2['timestamp'])
    timestamp_mex1_ms = int(timestamp_mex1_parsed.timestamp() * 1000)
    timestamp_mex2_ms = int(timestamp_mex2_parsed.timestamp() * 1000)
    
    # Position
    mex1_lat = float(mex1['Latitude']) / 10**7
    mex1_lon = float(mex1['Longitude']) / 10**7
    mex2_lat = float(mex2['Latitude']) / 10**7
    mex2_lon = float(mex2['Longitude']) / 10**7
    pos1 = (mex1_lat, mex1_lon)
    pos2 = (mex2_lat, mex2_lon)
    
    # Deltas
    delta_time = (timestamp_mex2_ms - timestamp_mex1_ms)
    delta_distance = hs.haversine(pos1, pos2, unit=hs.Unit.METERS)
    
    print(f'\nDelta time:\t{delta_time} ms\n')
    print(f'Delta distance:\t{round(delta_distance, 2)} m\n\n')
    
    if delta_time > 1500 or delta_distance > 21:
        return False
    else:
        return True
    
def art_attach(data: list[dict]) -> list[dict]:
    y = 0
    attach_count = 0
    for y in range(len(data)-1):
        if data[y]['stationID'] != data[y+1]['stationID']:
            new = data[y]['stationID']
            old = data[y+1]['stationID']
            if attach_eval(data[y], data[y+1]):
                attach_count += 1
                while old == data[y+1]['stationID']:
                    y = y + 1
                    data[y]['stationID'] = new
                    if y == len(data)-1:
                        break
               
    print(f'\nAttached {attach_count} messages.\n')         
    return data
                
def cam_attach(last_processing_date: str) -> None:
    
    input_directory = "dataset_stage5/cam/"
    output_directory = "dataset_stage6/cam/"
    
    for dir in os.listdir(input_directory):
        
        os.makedirs(os.path.join(output_directory, dir), exist_ok=True)
        
        print(f'Serving {dir}...')
        
        for file in os.listdir(os.path.join(input_directory, dir)):
            print(f'Serving {file}...')
            file_date = file.split('gn_')[1].split('_attached_parsed.json')[0]
            if file_date < last_processing_date:
                continue
            input_file = os.path.join(input_directory, dir, file)
            output_file = os.path.join(output_directory, dir, file)
            
            with open(input_file, 'r') as inputt, open(output_file, 'w') as outputt:
                data = json.load(inputt)
                attached_data = art_attach(data)
                json.dump(attached_data, outputt)
            
            
if __name__ == "__main__":
    cam_attach(day_last_processing_date = '2024-05-31')