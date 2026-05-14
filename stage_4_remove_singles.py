import os, json


def remove_singles(last_processing_date: str) -> None:
    input_directory = "dataset_stage3/cam/"
    output_directory = "dataset_stage4/cam/"

    for dir in os.listdir(input_directory):
        os.makedirs(os.path.join(output_directory, dir), exist_ok=True)
        for file in os.listdir(os.path.join(input_directory, dir)):
            file_date = file.split('gn_')[1].split('_attached_parsed.json')[0]
            
            if file_date < last_processing_date:
                continue
            
            input_file = os.path.join(input_directory, dir, file)
            output_file = os.path.join(output_directory, dir, file)
        
            f1 = open(input_file, 'r')
            data = json.load(f1)
            f1.close()
        
            station_message_count = {}
            for entry in data:
                station_id = entry['stationID']
                if station_id not in station_message_count:
                    station_message_count[station_id] = 0
                station_message_count[station_id] += 1
        
            refined_data = [entry for entry in data if station_message_count[entry['stationID']] > 1]
            with open(output_file, 'w') as f2:
                json.dump(refined_data, f2)
        

    input_directory = "dataset_stage3/denm/"
    output_directory = "dataset_stage4/denm/"

    for dir in os.listdir(input_directory):
        os.makedirs(os.path.join(output_directory, dir), exist_ok=True)
    
        for file in os.listdir(os.path.join(input_directory, dir)):
            file_date = file.split('gn_')[1].split('_attached_parsed.json')[0]
            if file_date < last_processing_date:
                continue
            os.system(f"cp {os.path.join(input_directory, dir, file)} {os.path.join(output_directory, dir, file)}")


            
