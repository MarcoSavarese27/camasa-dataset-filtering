import os, json

def empty_remover(input_directory: str, output_directory: str, last_processing_date: str) -> None:
    for dir in os.listdir(input_directory):
        if dir == 'removed_logs':
            continue
        for file in os.listdir(os.path.join(input_directory, dir)):
            file_date = file.split('gn_')[1].split('_attached_parsed.json')[0]
            
            if file_date < last_processing_date:
                continue
            
            input_file = os.path.join(input_directory, dir, file)
            output_file = os.path.join(output_directory, dir, file)
            with open(input_file, 'r') as f1:
                data = json.load(f1)
            if data:
                os.makedirs(os.path.join(output_directory, dir), exist_ok=True)
                with open(output_file, 'w') as f2:
                    json.dump(data, f2)

def remove_empties(last_processing_date: str) -> None:
    
    input_file = 'dataset_stage2/cam2/'
    output_file = 'dataset_stage3/cam/'

    os.makedirs(output_file, exist_ok=True)
    
    empty_remover(input_file, output_file, last_processing_date)
    
    input_file = 'dataset_stage2/denm/'
    output_file = 'dataset_stage3/denm/'
    
    os.makedirs(output_file, exist_ok=True)
    
    empty_remover(input_file, output_file, last_processing_date)


