import os, json, pytz
from datetime import datetime

def convert_and_parse(json_path:str, rsu:str) -> None:
            
    f = open(json_path,'r')
    data = json.load(f)

    list = []
    count = 1

    timestamp = None
    source_address = None
    Protocol_version = None
    Longitude = None
    Latitude = None
    Altitude = None
    Speed = None
    Heading = None
    messageID = None
    stationID = None
    stationType = None
    generationDeltaTime = None
    
    #DENM SPECIFIC
    causeCode = None
    subCauseCode = None
    
    for i in data:
        
        tmp = i['_source']['layers']['frame']
        if '_ws.malformed' in i['_source']['layers']: #pacchetto marformato o senza contenuto its, skip
            continue
        #case CAM MESSAGE
        if tmp['frame.protocols'] != 'wlan:llc:gnw' and i['_source']['layers']['its']['its.ItsPduHeader_element']['its.messageId'] == '2':
            Packet_ID = count
            
            if 'frame.time' in i['_source']['layers']['frame']:
                timestamp = i['_source']['layers']['frame']['frame.time']
            if 'wlan.sa' in i['_source']['layers']['wlan']:
                source_address = i['_source']['layers']['wlan']['wlan.sa']
            if 'its.protocolVersion' in i['_source']['layers']['its']['its.ItsPduHeader_element']:
                Protocol_version = i['_source']['layers']['its']['its.ItsPduHeader_element']['its.protocolVersion']
            if 'its.stationType' in i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']:
                stationType = i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']['its.stationType']
            if 'its.messageId' in i['_source']['layers']['its']['its.ItsPduHeader_element']:
                messageID = i['_source']['layers']['its']['its.ItsPduHeader_element']['its.messageId']
            if 'its.stationId' in i['_source']['layers']['its']['its.ItsPduHeader_element']:
                stationID = i['_source']['layers']['its']['its.ItsPduHeader_element']['its.stationId']
            if 'its.longitude' in i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']['its.referencePosition_element']:
                Longitude = i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']['its.referencePosition_element']['its.longitude']
            if 'its.latitude' in i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']['its.referencePosition_element']:
                Latitude = i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']['its.referencePosition_element']['its.latitude']
            if 'its.altitudeValue' in i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']['its.referencePosition_element']['its.altitude_element']:
                Altitude = i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.basicContainer_element']['its.referencePosition_element']['its.altitude_element']['its.altitudeValue']
            if 'cam.generationDeltaTime' in i['_source']['layers']['its']['cam.CamPayload_element']:
                generationDeltaTime = i['_source']['layers']['its']['cam.CamPayload_element']['cam.generationDeltaTime']
            if 'cam.basicVehicleContainerHighFrequency_element' in i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.highFrequencyContainer_tree']:
                Speed = i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.highFrequencyContainer_tree']['cam.basicVehicleContainerHighFrequency_element']['cam.speed_element']['its.speedValue']
            if 'cam.basicVehicleContainerHighFrequency_element' in i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.highFrequencyContainer_tree']:
                Heading = i['_source']['layers']['its']['cam.CamPayload_element']['cam.camParameters_element']['cam.highFrequencyContainer_tree']['cam.basicVehicleContainerHighFrequency_element']['cam.heading_element']['its.headingValue']
            
            dict = {'Packet_ID' : count,
                    'timestamp' : timestamp,
                    'source_address' : source_address,
                    'Protocol_version' : Protocol_version,
                    'stationType' : stationType,
                    'messageID' : messageID,
                    'stationID' : stationID,
                    'Longitude' : Longitude,
                    'Latitude' : Latitude,
                    'Altitude' : Altitude,
                    'Heading' : Heading,
                    'Speed' : Speed,
                    'generationDeltaTime' : generationDeltaTime,
                    'originating_rsu' : rsu}
                    
            list.append(dict)
            count = count + 1
        elif tmp['frame.protocols'] != 'wlan:llc:gnw' and i['_source']['layers']['its']['its.ItsPduHeader_element']['its.messageId'] == '1':
            
            #case DENM message
            if 'frame.time' in i['_source']['layers']['frame']:
                timestamp = i['_source']['layers']['frame']['frame.time']
            if 'wlan.sa' in i['_source']['layers']['wlan']:
                source_address = i['_source']['layers']['wlan']['wlan.sa']
            if 'its.protocolVersion' in i['_source']['layers']['its']['its.ItsPduHeader_element']:
                Protocol_version = i['_source']['layers']['its']['its.ItsPduHeader_element']['its.protocolVersion']
            if 'its.messageId' in i['_source']['layers']['its']['its.ItsPduHeader_element']:
                messageID = i['_source']['layers']['its']['its.ItsPduHeader_element']['its.messageId']
            if 'its.originatingStationId' in i['_source']['layers']['its']['denm.DenmPayload_element']['denm.management_element']['denm.actionId_element']:
                originatingStationID = i['_source']['layers']['its']['denm.DenmPayload_element']['denm.management_element']['denm.actionId_element']['its.originatingStationId']
            if 'its.stationId' in i['_source']['layers']['its']['its.ItsPduHeader_element']:
                stationID = i['_source']['layers']['its']['its.ItsPduHeader_element']['its.stationId']
            if 'its.latitude' in i['_source']['layers']['its']['denm.DenmPayload_element']['denm.management_element']['denm.eventPosition_element']:
                latitude = i['_source']['layers']['its']['denm.DenmPayload_element']['denm.management_element']['denm.eventPosition_element']['its.latitude']
            if 'its.longitude' in i['_source']['layers']['its']['denm.DenmPayload_element']['denm.management_element']['denm.eventPosition_element']:
                longitude = i['_source']['layers']['its']['denm.DenmPayload_element']['denm.management_element']['denm.eventPosition_element']['its.longitude']
            

            if 'denm.situation_element' in i['_source']['layers']['its']['denm.DenmPayload_element']:

                if 'its.ccAndScc' in i['_source']['layers']['its']['denm.DenmPayload_element']['denm.situation_element']['denm.eventType_element']:
                    causeCode = i['_source']['layers']['its']['denm.DenmPayload_element']['denm.situation_element']['denm.eventType_element']['its.ccAndScc']
                if 'its.ccAndScc' in i['_source']['layers']['its']['denm.DenmPayload_element']['denm.situation_element']['denm.eventType_element']:
                    subCauseCode = i['_source']['layers']['its']['denm.DenmPayload_element']['denm.situation_element']['denm.eventType_element']['its.ccAndScc']
                else:
                    causeCode = 'N/A'
                    subCauseCode = "N/A"

            dict = {'Packet_ID' : count,
                    'timestamp' : timestamp,
                    'source_address' : source_address,
                    'Protocol_version' : Protocol_version,
                    'messageID' : messageID,
                    'stationID' : stationID,
                    'originatingStationID' : originatingStationID,
                    'causeCode' : causeCode,
                    'subCauseCode' : subCauseCode,
                    'Longitude' : longitude,
                    'Latitude' : latitude,
                    'originating_rsu': rsu
                }
                    
            list.append(dict)
            count = count + 1
            
            
    if len(list) == 0:
        count = 1
        for y in data:
            tmp = y['_source']['layers']['frame']
            #case CAM MESSAGE
            if tmp['frame.protocols'] == 'wlan:llc:gnw':
                #case GNW message
                    if 'frame.time' in y['_source']['layers']['frame']:
                        timestamp = y['_source']['layers']['frame']['frame.time']
                    if 'wlan.sa' in y['_source']['layers']['wlan']:
                        source_address = y['_source']['layers']['wlan']['wlan.sa']
                            
                    dict = {'Packet_ID' : count,
                            'timestamp' : timestamp,
                            'source_address' : source_address,
                            'messageID' : "GNW",
                            'originating_rsu': rsu
                        }
                    list.append(dict)
                    count = count + 1

    # Closing file
    f.close()

    os.system(f'rm "{json_path}"')

            

    pcap_to_list_parsed = json_path.replace('.json','_heading_parsed.json')
            
    with open(pcap_to_list_parsed, 'w') as fout:
        json.dump(list, fout)

def parse(input_directory: str, last_processing_date: str) -> None:
    
    output_directory = "dataset_stage0/"
    for dir in os.listdir(input_directory):
        os.makedirs(os.path.join(output_directory, dir), exist_ok=True)
        
        print(f'Serving {dir}...')
        if dir == 'raspberry_pcaps' or dir == '10.0.1.155':
            continue
        
        
        for file in os.listdir(os.path.join(input_directory, dir)):
            
            if file.endswith('.pcap'):
                file_date = file.split('gn_')[1].split('.pcap')[0]
                
                if file_date > last_processing_date:
                    print(f'Serving {file}...')
                    json_filename = file.replace('.pcap', '.json')
                    print(f'Parsing {file} to {json_filename}...')
                    os.system(f'tshark -r "{os.path.join(input_directory, dir, file)}" -T json > "{os.path.join(input_directory, dir, json_filename)}"')
                    convert_and_parse(os.path.join(input_directory, dir, json_filename), dir)
                    os.system(f'mv "{os.path.join(input_directory, dir, json_filename.replace(".json","_heading_parsed.json"))}" "{os.path.join(output_directory, dir, json_filename.replace(".json","_heading_parsed.json"))}"')