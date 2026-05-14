import json, os

def jannik_thinner(input_file: str, output_file_cam: str, output_file_denm: str):
    with open(input_file, 'r') as inputt, open(output_file_cam, 'w') as outputt_cam, open(output_file_denm, 'w') as outputt_denm:
        lines = inputt.read()
        json_data = json.loads(lines)
        thinned_data_cam = []
        thinned_data_denm = []
        count_cam = 1
        count_denm = 1
        
        for entry in json_data:
            if entry['messageID'] == "2":
                new_entry = {'OrderNumber': count_cam, **{key: entry[key] for key in ['Packet_ID', 'timestamp', 'source_address', 'stationID', 'Longitude', 'Latitude', 'Heading', 'Speed', 'generationDeltaTime'] if key in entry}}
                thinned_data_cam.append(new_entry)
                count_cam += 1
            if entry['messageID'] == "1":
                new_entry = {'OrderNumber': count_denm, **{key: entry[key] for key in ['Packet_ID', 'timestamp', 'source_address', 'messageID', 'originatingStationID', 'causeCode', 'subCauseCode' ,'stationID','Longitude','Latitude'] if key in entry}}
                thinned_data_denm.append(new_entry)
                count_denm += 1
        
        c = json.dumps(thinned_data_cam)
        d = json.dumps(thinned_data_denm)
        outputt_cam.write(c)
        outputt_denm.write(d)
        

def thinner(last_processing_date: str) -> None:
    
    input_directory = "dataset_stage0/"
    output_directory_cam = 'dataset_stage1/cam/'
    output_directory_denm = 'dataset_stage1/denm/'
    for dir in os.listdir(input_directory):
        if dir == 'raspberry_pcaps':
            continue
        
        os.makedirs(os.path.join(output_directory_cam, dir), exist_ok=True)
        os.makedirs(os.path.join(output_directory_denm, dir), exist_ok=True)
        
        print(f'Serving {dir}...')
        for file in os.listdir(os.path.join(input_directory, dir)):
            i = 0
            
            if file.endswith('.json'):
                file_date = file.split('gn_')[1].split('_heading_parsed.json')[0]
                if file_date > last_processing_date:
                    print(f'Serving {file}...')
                    input_file = os.path.join(input_directory, dir, file)
                    output_cam_name = file.split('.json')[0] + '_cam_thinned.json'
                    output_denm_name = file.split('.json')[0] + '_denm_thinned.json'
                    output_file_cam = os.path.join(output_directory_cam, dir, output_cam_name)
                    output_file_denm = os.path.join(output_directory_denm, dir, output_denm_name)
                    jannik_thinner(input_file, output_file_cam, output_file_denm)