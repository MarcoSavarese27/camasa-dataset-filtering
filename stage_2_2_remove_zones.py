import os, json
from shapely.geometry import Point, Polygon

tangenziale_coords = [
    (44.663819, 10.939523),
    (44.663234, 10.939255),
    (44.664419, 10.936802),
    (44.664918, 10.937577)
]

tangenziale = Polygon([(lat, lon) for lat, lon in tangenziale_coords])

def remove_zones(last_processing_date: str) -> None:
    input_directory = "dataset_stage2/cam/"
    output_directory = "dataset_stage2/cam2/"
    records = 0

    for dir in os.listdir(input_directory):
        
        os.makedirs(os.path.join(output_directory, dir), exist_ok=True)
        os.makedirs(os.path.join(output_directory, "removed_logs/", dir), exist_ok=True)
    
        for filename in os.listdir(os.path.join(input_directory, dir)):
        
            if filename == 'gn_2025-07-09_attached_parsed.json':
                continue 
            
            file_date = filename.split('gn_')[1].split('_attached_parsed.json')[0]
            
            if file_date < last_processing_date:
                continue
            
            f = open(os.path.join(input_directory, dir, filename), 'r')
            data = json.load(f)
            f.close()
        
            if len(data) == 0:
                continue
        
            foil = open(os.path.join(output_directory, "removed_logs/", dir, f"{filename}.txt"), 'a+')
            print (f"Processing {filename} with {len(data)} entries...")
            filtered_data = []
            
            for y in data:
                
                lat = float(y['Latitude']) / 10**7
                lon = float(y['Longitude']) / 10**7

                vehicle_point = Point(lat, lon)

                if tangenziale.contains(vehicle_point):
                    records += 1
                    print(f"Removing entry {y} from {filename} due to zone restriction: TANGENZIALE")
                    foil.write(f"{float(y['Latitude']) / 10**7}, {float(y['Longitude']) / 10**7}\n")
                    continue
        
                if (44.6508085 <= int(y['Latitude'])/ 10**7 <= 44.657932 and 10.918369 <= int(y['Longitude'])/ 10**7 <= 10.918927) or \
                (44.656971 <= int(y['Latitude'])/ 10**7 <= 44.657932 and 10.917779 <= int(y['Longitude'])/ 10**7 <= 10.918927) or \
                (44.656696 <= int(y['Latitude'])/ 10**7 <= 44.657932 and 10.918348 <= int(y['Longitude'])/ 10**7 <= 10.918927):
                    print(f"Removing entry {y} from {filename} due to zone restriction: RECTANGLE")
                    foil.write(f"{float(y['Latitude']) / 10**7}, {float(y['Longitude']) / 10**7}\n")
                    records += 1
                    continue
                
                filtered_data.append(y)
            
            data = filtered_data
                
            if len(data) == 0:
                continue
            n = open(os.path.join(output_directory, dir, filename), 'w')
            json.dump(data, n)
            n.close()
        
    print(f"Total records removed: {records}")