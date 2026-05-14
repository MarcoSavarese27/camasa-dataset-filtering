# Author : Marco Savarese

import os
import json

def margaret_attatcher_1(input_directory: str, output_directory: str, last_processing_date: str, cam:bool) -> None:
    
    for dir in os.listdir(input_directory):
        file_dates = {}
        for file in os.listdir(os.path.join(input_directory, dir)):
        
            os.makedirs(os.path.join(output_directory, dir), exist_ok=True)

            if cam:
                file_date = file.split('_heading_parsed_cam_thinned.json')[0].split('gn_')[1].split('.')[0]
            else:
                file_date = file.split('_heading_parsed_denm_thinned.json')[0].split('gn_')[1].split('.')[0]
            
            if file_date < last_processing_date:
                continue
            
            if file_date not in file_dates.keys():
                file_dates[file_date] = []
            
            file_dates[file_date].append(file)
    
        for file_date in file_dates.keys():
            
            print(f'\n Directory {dir}: Processing {file_date} with {len(file_dates[file_date])} files.\n')
            outputt = open(os.path.join(output_directory, dir, f'gn_{file_date}_attached_parsed.json'), 'w') 
            entries = []
            
            for file in file_dates[file_date]:
                
                inputt = open(os.path.join(input_directory, dir, file), 'r')
                data = json.load(inputt)
                inputt.close()
                
                for entry in data:
                    if cam:
                        new_entry = {key: entry[key] for key in ['timestamp', 'source_address', 'stationID', 'Longitude', 'Latitude', 'Heading', 'Speed', 'generationDeltaTime'] if key in entry}
                    else:
                        new_entry = {key: entry[key] for key in ['timestamp', 'source_address', 'messageID', 'originatingStationID', 'causeCode', 'subCauseCode','stationID','Longitude','Latitude'] if key in entry}
                        
                    entries.append(new_entry)
                
            json.dump(entries, outputt)
            outputt.close()
        
                
def attacher(last_processing_date: str) -> None:
    margaret_attatcher_1('dataset_stage1/cam/', 'dataset_stage2/cam/', last_processing_date, cam=True)
    margaret_attatcher_1('dataset_stage1/denm/', 'dataset_stage2/denm/', last_processing_date, cam=False)
    
    
                
            

        


        