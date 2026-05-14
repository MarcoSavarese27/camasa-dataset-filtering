import json, os

def remove_rsus(last_processing_date: str) -> None:
    input_directory = "dataset_stage4/cam/"
    output_directory = "dataset_stage5/cam/"
    ai_cam_file = "IA_cam_Haura_vehicles_id.txt"
    ai_cam = []
    rsus = ['12120', '12121', '12122', '12123', '12124', '12125', '12126', '12127', '12128', '12130', '12131', '12132', '12134', '12151', '12152', '12153', '12154', '12155', '4316', '12345678', '0825', '107', '108', '109']
    
    

    with open(ai_cam_file, 'r') as f:
        ai_cam = [line.strip() for line in f.readlines()]
    
    excluded_values = rsus + ai_cam
       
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
        
            inputt = open(input_file, 'r')
            data = json.load(inputt)
            inputt.close()
        
            data_new = [entry for entry in data if entry['stationID'] not in excluded_values]
            
        
            if len(data_new) > 0:
                outputt = open(output_file, 'w')
                json.dump(data_new, outputt)
                outputt.close()
    
    input_directory = "dataset_stage4/denm/"
    output_directory = "dataset_stage5/denm/"

    for dir in os.listdir(input_directory):
        os.makedirs(os.path.join(output_directory, dir), exist_ok=True)
    
        for file in os.listdir(os.path.join(input_directory, dir)):
            file_date = file.split('gn_')[1].split('_attached_parsed.json')[0]
            if file_date < last_processing_date:
                continue
            os.system(f"cp {os.path.join(input_directory, dir, file)} {os.path.join(output_directory, dir, file)}")



