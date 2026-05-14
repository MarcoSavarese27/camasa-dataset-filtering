from datetime import datetime
import os, json, pytz

def get_file_date(file:str, cam:bool) -> str:
    if cam:
        file_date = file.split('_heading_parsed_cam_thinned.json')[0].split('gn_')[1].split('.')[0]
    else:
        file_date = file.split('_heading_parsed_denm_thinned.json')[0].split('gn_')[1].split('.')[0]
    return file_date

def get_file_date_from_pcap(file:str) -> str:
    file_date = file.split('gn_')[1].split('.pcap')[0]
    return file_date