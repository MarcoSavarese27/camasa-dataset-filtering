from stage_0_parse import parse
from stage_1_thin import thinner
from stage_2_1_attach_files import attacher
from stage_2_2_remove_zones import remove_zones
from stage_3_remove_empties import remove_empties
from stage_4_remove_singles import remove_singles
from stage_5_remove_rsus import remove_rsus
from stage_6_attach_traces import cam_attach
from stage_end_interpolate import interpolate
from datetime import datetime
import pytz, os

INPUT = os.environ.get("INPUT_DIR", 'pcap')

date_file = open('last_processing.txt', 'r')
last_processing_date = date_file.read()
date_file.close()
current_time = datetime.now(pytz.timezone('Etc/GMT-1')).strftime('%Y-%m-%d.%H%M%S')

print("Starting CAM-DENM parsing and processing pipeline...")
parse(INPUT, last_processing_date)
print("-" * 50 + "\n")
print("Parsing complete. Starting thinning process...")
thinner(last_processing_date)
print("-" * 50 + "\n")
print("Thinning complete. Starting attachment process...")

day_last_processing_date = last_processing_date.split('.')[0]

attacher(day_last_processing_date)
print("-" * 50 + "\n")
print("Attachment complete. Starting zone removal process...")
remove_zones(day_last_processing_date)
print("-" * 50 + "\n")
print("Zone removal complete. Starting empty entry removal process...")
remove_empties(day_last_processing_date)
print("-" * 50 + "\n")
print("Empty entry removal complete. Starting single entry removal process...")
remove_singles(day_last_processing_date)
print("-" * 50 + "\n")
print("Single entry removal complete. Starting RSU removal process...")
remove_rsus(day_last_processing_date)
print("-" * 50 + "\n")
print("RSU removal complete. Starting trace attachment process...")
cam_attach(day_last_processing_date)
print("-" * 50 + "\n")
print("RSU removal complete. Starting interpolation process...")
interpolate(day_last_processing_date)
print("-" * 50 + "\n")
print("All processing complete! Check the output directory for results.")

date_file = open('last_processing.txt', 'w')
date_file.write(current_time)
date_file.close()